from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import (
    pressure_riccati_dangerous_subquadratic_storage_no_go as dangerous,
)
from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous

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
    "5997e9794f4f7f745db848afce2b0b8911c0e7fe546c71a7caed8ed91f41f077"
)
SOURCE_SUMMARY_PATH = (
    "research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/"
    "pressure-riccati-dangerous-subquadratic-storage-no-go-summary.json"
)
SOURCE_CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/"
    "pressure-riccati-dangerous-subquadratic-storage-no-go.json"
)
SOURCE_DEPENDENCY_PATHS: tuple[str, ...] = tuple(
    dict.fromkeys(
        (
            SOURCE_SUMMARY_PATH,
            *(path for _, path in dangerous.EXPECTED_EVIDENCE_ARTIFACTS),
            *dangerous.SOURCE_DEPENDENCY_PATHS,
        )
    )
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "periodic_localization",
    "pressure_localization",
    "expanding_torus",
    "scaling",
    "storage_class",
    "no_go",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_localized_dangerous_storage_no_go.py",
    ),
    ("source_certificate", SOURCE_CERTIFICATE_PATH),
    ("source_summary", SOURCE_SUMMARY_PATH),
    ("proof", "proofs/pressure-riccati-localized-dangerous-storage-no-go.md"),
    (
        "research_record",
        "research/pressure-riccati-localized-dangerous-storage-no-go.md",
    ),
    (
        "evidence_readme",
        "research/runs/pressure-riccati-localized-dangerous-storage-no-go/README.md",
    ),
    (
        "certificate",
        "research/runs/pressure-riccati-localized-dangerous-storage-no-go/"
        "pressure-riccati-localized-dangerous-storage-no-go.json",
    ),
    (
        "test",
        "tests/test_pressure_riccati_localized_dangerous_storage_no_go.py",
    ),
)


class _LocalizedDangerousModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_LocalizedDangerousModel):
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


class SourcePacketCertificate(_LocalizedDangerousModel):
    source_schema: Literal["pressure-riccati-dangerous-subquadratic-storage-no-go-v1"]
    source_mathematical_sha256: Sha256Digest
    source_summary_required_for_evidence_seal: Literal[True]
    positive_periodic_source_reconstructed: Literal[True]
    periodic_pressure_source_zero_mode: Literal[True]
    connected_rank_three_source: Literal[True]

    @model_validator(mode="after")
    def authenticated_source(self) -> Self:
        source = _authenticated_source_packet()
        if (
            self.source_mathematical_sha256 != SOURCE_MATHEMATICAL_SHA256
            or source.mathematical_sha256 != self.source_mathematical_sha256
        ):
            raise ValueError("dangerous-subquadratic mathematical source changed")
        if not (
            source.source.true_three_dimensional_periodic_trajectory
            and source.truth_boundary.true_three_dimensional_periodic_trajectory
            and source.truth_boundary.dangerous_region_subquadratic_storage_refuted
        ):
            raise ValueError("source packet lost its proved three-dimensional boundary")
        pressure_source = instantaneous._pressure_source(instantaneous._base_field())
        if pressure_source.get((0, 0, 0), instantaneous.ZERO) != instantaneous.ZERO:
            raise ValueError("periodic pressure-Poisson source acquired a zero mode")
        return self


@cache
def _authenticated_source_packet() -> (
    dangerous.PressureRiccatiDangerousSubquadraticStorageNoGoCertificate
):
    return dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go()


class PeriodicToCompactLocalizationStatement(_LocalizedDangerousModel):
    parameter_regime: Literal["theta<201_and_eta>3/(201-theta)"]
    periodic_vector_potential: Literal["curl(A_per)=v"]
    core_cube: Literal["Q_m=(-pi*m,pi*m)^3_contains_m^3_period_cells"]
    transition_width: Literal["h_m=m^(1/2)"]
    cutoff: Literal["W_m=curl(chi_m*A_per)"]
    transition_volume: Literal["O(m^(5/2))=o(m^3)"]
    compact_smooth_divergence_free_mean_zero: Literal[True]
    local_observable_density_limit: Literal[
        "(K,E,P,R,Qnu)(W_m)/volume(Q_m)->(K,E,P,R,Qnu)(v)/volume(T_2pi^3)"
    ]
    pressure_observable_density_limit: Literal["Qp_R3(W_m)/volume(Q_m)->Qp_T3(v)/volume(T_2pi^3)"]
    strict_compact_witness_exists: Literal[True]
    localization_scale_frozen_before_frequency: Literal[True]
    finite_localization_scale_computed: Literal[False]
    compact_witness_coefficients_recorded: Literal[False]
    evidence_kind: Literal["analytic_proof_not_numerical_enclosure"]


class PressureLocalizationStatement(_LocalizedDangerousModel):
    pressure_source: Literal["q(U)=partial_i(U_j)*partial_j(U_i)"]
    pressure_equation: Literal["-Delta(p_U)=q(U)"]
    pressure_source_mean: Literal["integral(q(U))=0"]
    hessian_multiplier: Literal["Hess(-Delta)^(-1)_bounded_degree_zero"]
    folner_limit: Literal[
        "volume(Q_m)^(-1)<1_Qm*f,T_R3(1_Qm*g)>->volume(T3)^(-1)<f,T_T3(g)>_for_mean_zero_g"
    ]
    boundary_source_error: Literal["norm_L2(q(W_m)-1_Qm*q(v))=o(m^(3/2))"]
    boundary_vorticity_tensor_error: Literal[
        "norm_L2(Omega_m_tensor_Omega_m-1_Qm*omega_tensor_omega)=o(m^(3/2))"
    ]
    zero_mode_cancellation_essential: Literal[True]
    theorem_proved_analytically: Literal[True]
    numerical_pressure_error_enclosed: Literal[False]


class ExpandingTorusStatement(_LocalizedDangerousModel):
    torus: Literal["T_n^3=R^3/(2*pi*n*Z^3)"]
    fixed_compact_witness_periodized_once: Literal[True]
    fourier_mesh: Literal["1/n"]
    pressure_source_zero_integral: Literal[True]
    pressure_hessian_limit: Literal["Hess(p_Tn(W^(n)))->Hess(p_R3(W))_uniformly_on_support(W)"]
    rescaled_equation: Literal["partial_s(V_n)=Delta(V_n)+eta*N_n(V_n)"]
    rescaled_initial_datum: Literal["V_n(0)=W^(n)"]
    uniform_initial_raw_H5_norm: Literal[True]
    uniform_sobolev_algebra_embedding_and_multiplier_constants: Literal[True]
    common_rescaled_interval: Literal["0<=s<=c(W,theta,eta)"]
    uniform_positive_r: Literal["r(V_n(s))>=rho"]
    uniform_positive_margin: Literal["F_(theta,eta)(V_n(s))>=delta"]
    local_constants_existential: Literal[True]
    convergence_rate_certified: Literal[False]
    minimum_torus_size_computed: Literal[False]
    numerical_c_rho_delta_certified: Literal[False]


class LocalizedCovarianceCertificate(_LocalizedDangerousModel):
    ns_sign_convention: Literal["u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]"]
    domain_map: Literal["y=n*(x-x0)_from_T_2pi_to_T_(2pi*n)"]
    domain_map_is_diffeomorphism: Literal[True]
    jacobian: Literal["dx=n^-3*dy"]
    physical_amplitude: Literal["b_n=nu*eta*n"]
    physical_solution: Literal["u_n(t,x)=b_n*V_n(nu*n^2*t,n*(x-x0))"]
    kinetic_energy_powers: Literal["b^2*n^-3=nu^2*eta^2*n^-1"]
    enstrophy_powers: Literal["b^2*n^-1=nu^2*eta^2*n^1"]
    palinstrophy_powers: Literal["b^2*n^1=nu^2*eta^2*n^3"]
    stretching_powers: Literal["b^3*n^0=nu^3*eta^3*n^3"]
    r_powers: Literal["b^1*n^1=nu^1*eta^1*n^2"]
    pressure_numerator_powers: Literal["b^4*n^1=nu^4*eta^4*n^5"]
    viscous_numerator_powers: Literal["b^3*n^2=nu^3*eta^3*n^5"]
    qcal_powers: Literal["b^2*n^2=nu^2*eta^2*n^4"]
    physical_time_powers: Literal["nu^-1*n^-2"]
    integrated_margin_powers: Literal["nu^1*eta^2*n^2"]
    integrated_constant_powers: Literal["nu^1*n^-2"]
    l2_radius_squared_powers: Literal["nu^2*eta^2*n^-1"]
    exact_margin: Literal["Qcal_nu(u_n)-theta*r_+(u_n)^2=b_n^2*n^2*F_(theta,eta)(V_n)"]


class LocalBallStorageClass(_LocalizedDangerousModel):
    functional_domain: Literal["smooth_mean_zero_divergence_free_fixed_torus_states"]
    one_functional_independent_of_frequency: Literal[True]
    one_ball_radius: Literal["R_star>0"]
    envelope: Literal["M_Z(R_star)=sup_(smooth_w:||w||_2<=R_star)|Z(w)|<infinity"]
    endpoint_radius_squared: Literal["R_n^2=nu^2*eta^2*norm_L2(W)^2/n"]
    ball_entry_condition: Literal["R_n^2<=R_star^2"]
    energy_identity: Literal["norm_L2(u_n(t))^2<=R_n^2"]
    endpoint_difference: Literal["abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z(R_star)"]
    no_continuity_or_differentiability_required: Literal[True]
    pointwise_finiteness_alone_sufficient: Literal[False]


class LocalizedDangerousStorageNoGo(_LocalizedDangerousModel):
    candidate_bound: Literal[
        "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt<=plus_or_minus_[Z(u(T))-Z(u(0))]"
    ]
    quantifiers: Literal[
        "for_every_theta<201_and_eta>3/(201-theta)_there_exists_one_fixed_compact_W_"
        "then_for_every_fixed_nu,lambda1>0_finite_C0>=0_R_star>0_and_single_"
        "frequency_independent_Z_with_M_Z(R_star)<infinity_all_sufficiently_large_n_fail"
    ]
    threshold_dependence: Literal[
        "n0_depends_on_v,theta,eta,W,nu,lambda1,C0,Z,R_star,M_Z_and_analytic_constants"
    ]
    interval: Literal["T_n=c/(nu*n^2)"]
    pointwise_r_bound: Literal["r(u_n(t))>=nu*eta*n^2*rho>0"]
    lower_bound: Literal["integral_candidate>=c*nu*eta^2*delta*n^2-C0*c*nu*lambda1^2/n^2"]
    either_endpoint_orientation_refuted: Literal[True]
    arbitrary_locally_bounded_quadratic_coefficient_refuted: Literal[True]
    result_status: Literal["analytic_theorem_with_machine_replayed_source_and_covariance"]


class TruthBoundary(_LocalizedDangerousModel):
    periodic_source_replayed: Literal[True]
    periodic_pressure_source_zero_mode_replayed: Literal[True]
    localized_covariance_machine_replayed: Literal[True]
    periodic_to_compact_localization_analytic: Literal[True]
    expanding_torus_pressure_limit_analytic: Literal[True]
    uniform_local_interval_analytic: Literal[True]
    finite_compact_witness_constructed: Literal[False]
    numerical_localization_scale_certified: Literal[False]
    numerical_pressure_convergence_rate_certified: Literal[False]
    numerical_common_interval_certified: Literal[False]
    true_three_dimensional_periodic_trajectory: Literal[True]
    dangerous_region_locally_L2_bounded_storage_refuted: Literal[True]
    arbitrary_quadratic_locally_L2_bounded_storage_refuted: Literal[True]
    storage_unbounded_on_every_local_L2_ball_refuted: Literal[False]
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
    verdict: Literal["LOCALIZED_DANGEROUS_LOCAL_L2_BALL_STORAGE_NO_GO_ONLY"]


class PressureRiccatiLocalizedDangerousMathematicalPayload(_LocalizedDangerousModel):
    source: SourcePacketCertificate
    periodic_localization: PeriodicToCompactLocalizationStatement
    pressure_localization: PressureLocalizationStatement
    expanding_torus: ExpandingTorusStatement
    scaling: LocalizedCovarianceCertificate
    storage_class: LocalBallStorageClass
    no_go: LocalizedDangerousStorageNoGo
    truth_boundary: TruthBoundary


class PressureRiccatiLocalizedDangerousStorageNoGoCertificate(
    PressureRiccatiLocalizedDangerousMathematicalPayload
):
    schema_version: Literal["pressure-riccati-localized-dangerous-storage-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiLocalizedDangerousMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("localized dangerous mathematical payload digest mismatch")
        return self


class AbstractLargeTorusObservables(_LocalizedDangerousModel):
    kinetic_energy: PositiveExactScalar
    enstrophy: PositiveExactScalar
    palinstrophy: NonnegativeExactScalar
    stretching: PositiveExactScalar
    pressure_numerator: ExactScalar
    viscous_numerator: ExactScalar


class LocalizedScalingParameters(_LocalizedDangerousModel):
    theta: ThetaBelowThreshold
    eta: PositiveExactScalar
    viscosity: PositiveExactScalar
    frequency: PositiveInteger
    c0: NonnegativeExactScalar
    lambda1: PositiveExactScalar
    storage_radius_squared: PositiveExactScalar
    observables: AbstractLargeTorusObservables

    @model_validator(mode="after")
    def theorem_domain(self) -> Self:
        if self.eta <= Fraction(3) / (Fraction(201) - self.theta):
            raise ValueError("eta must lie strictly above the source admissibility threshold")
        values = self.observables
        r = values.stretching / values.enstrophy
        h = values.pressure_numerator / values.enstrophy
        g = values.viscous_numerator / values.enstrophy + r * values.palinstrophy / values.enstrophy
        margin = h - self.theta * r**2 + g / self.eta
        if r <= 0 or margin <= 0:
            raise ValueError(
                "abstract large-torus observables must lie in the strict theorem domain"
            )
        return self


class LocalizedScalingValues(_LocalizedDangerousModel):
    domain_jacobian: ExactRational
    physical_amplitude: ExactRational
    physical_kinetic_energy: ExactRational
    physical_enstrophy: ExactRational
    physical_palinstrophy: ExactRational
    physical_stretching: ExactRational
    physical_r: ExactRational
    physical_pressure_numerator: ExactRational
    physical_viscous_numerator: ExactRational
    physical_qcal: ExactRational
    physical_r_positive_part_squared: ExactRational
    physical_candidate_margin: ExactRational
    integrated_margin_per_rescaled_time: ExactRational
    integrated_constant_per_rescaled_time: ExactRational
    l2_radius_squared: ExactRational
    storage_radius_squared: ExactRational
    ball_entry_floor: PositiveInteger
    inside_storage_ball: bool


class EvidenceArtifact(_LocalizedDangerousModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiLocalizedDangerousEvidenceSummary(_LocalizedDangerousModel):
    schema_version: Literal["pressure-riccati-localized-dangerous-storage-no-go-summary-v1"]
    scope: Literal["dangerous_region_locally_L2_bounded_endpoint_storage_no_go_only"]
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
    evidence_kind: Literal["analytic_theorem_with_machine_replayed_source_and_covariance"]
    conclusion: Literal[
        "for_theta<201_no_fixed_endpoint_storage_uniformly_bounded_on_one_local_L2_ball_"
        "repairs_the_dangerous_region_bound"
    ]
    next_gate: Literal["derivative_sensitive_or_history_storage_with_true_pressure_Tao_filter"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("localized dangerous artifact roles or paths drifted")
        return self


def _build_mathematical_payload() -> PressureRiccatiLocalizedDangerousMathematicalPayload:
    return PressureRiccatiLocalizedDangerousMathematicalPayload(
        source=SourcePacketCertificate(
            source_schema="pressure-riccati-dangerous-subquadratic-storage-no-go-v1",
            source_mathematical_sha256=SOURCE_MATHEMATICAL_SHA256,
            source_summary_required_for_evidence_seal=True,
            positive_periodic_source_reconstructed=True,
            periodic_pressure_source_zero_mode=True,
            connected_rank_three_source=True,
        ),
        periodic_localization=PeriodicToCompactLocalizationStatement(
            parameter_regime="theta<201_and_eta>3/(201-theta)",
            periodic_vector_potential="curl(A_per)=v",
            core_cube="Q_m=(-pi*m,pi*m)^3_contains_m^3_period_cells",
            transition_width="h_m=m^(1/2)",
            cutoff="W_m=curl(chi_m*A_per)",
            transition_volume="O(m^(5/2))=o(m^3)",
            compact_smooth_divergence_free_mean_zero=True,
            local_observable_density_limit=(
                "(K,E,P,R,Qnu)(W_m)/volume(Q_m)->(K,E,P,R,Qnu)(v)/volume(T_2pi^3)"
            ),
            pressure_observable_density_limit=("Qp_R3(W_m)/volume(Q_m)->Qp_T3(v)/volume(T_2pi^3)"),
            strict_compact_witness_exists=True,
            localization_scale_frozen_before_frequency=True,
            finite_localization_scale_computed=False,
            compact_witness_coefficients_recorded=False,
            evidence_kind="analytic_proof_not_numerical_enclosure",
        ),
        pressure_localization=PressureLocalizationStatement(
            pressure_source="q(U)=partial_i(U_j)*partial_j(U_i)",
            pressure_equation="-Delta(p_U)=q(U)",
            pressure_source_mean="integral(q(U))=0",
            hessian_multiplier="Hess(-Delta)^(-1)_bounded_degree_zero",
            folner_limit=(
                "volume(Q_m)^(-1)<1_Qm*f,T_R3(1_Qm*g)>->volume(T3)^(-1)<f,T_T3(g)>_for_mean_zero_g"
            ),
            boundary_source_error="norm_L2(q(W_m)-1_Qm*q(v))=o(m^(3/2))",
            boundary_vorticity_tensor_error=(
                "norm_L2(Omega_m_tensor_Omega_m-1_Qm*omega_tensor_omega)=o(m^(3/2))"
            ),
            zero_mode_cancellation_essential=True,
            theorem_proved_analytically=True,
            numerical_pressure_error_enclosed=False,
        ),
        expanding_torus=ExpandingTorusStatement(
            torus="T_n^3=R^3/(2*pi*n*Z^3)",
            fixed_compact_witness_periodized_once=True,
            fourier_mesh="1/n",
            pressure_source_zero_integral=True,
            pressure_hessian_limit=("Hess(p_Tn(W^(n)))->Hess(p_R3(W))_uniformly_on_support(W)"),
            rescaled_equation="partial_s(V_n)=Delta(V_n)+eta*N_n(V_n)",
            rescaled_initial_datum="V_n(0)=W^(n)",
            uniform_initial_raw_H5_norm=True,
            uniform_sobolev_algebra_embedding_and_multiplier_constants=True,
            common_rescaled_interval="0<=s<=c(W,theta,eta)",
            uniform_positive_r="r(V_n(s))>=rho",
            uniform_positive_margin="F_(theta,eta)(V_n(s))>=delta",
            local_constants_existential=True,
            convergence_rate_certified=False,
            minimum_torus_size_computed=False,
            numerical_c_rho_delta_certified=False,
        ),
        scaling=LocalizedCovarianceCertificate(
            ns_sign_convention="u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]",
            domain_map="y=n*(x-x0)_from_T_2pi_to_T_(2pi*n)",
            domain_map_is_diffeomorphism=True,
            jacobian="dx=n^-3*dy",
            physical_amplitude="b_n=nu*eta*n",
            physical_solution="u_n(t,x)=b_n*V_n(nu*n^2*t,n*(x-x0))",
            kinetic_energy_powers="b^2*n^-3=nu^2*eta^2*n^-1",
            enstrophy_powers="b^2*n^-1=nu^2*eta^2*n^1",
            palinstrophy_powers="b^2*n^1=nu^2*eta^2*n^3",
            stretching_powers="b^3*n^0=nu^3*eta^3*n^3",
            r_powers="b^1*n^1=nu^1*eta^1*n^2",
            pressure_numerator_powers="b^4*n^1=nu^4*eta^4*n^5",
            viscous_numerator_powers="b^3*n^2=nu^3*eta^3*n^5",
            qcal_powers="b^2*n^2=nu^2*eta^2*n^4",
            physical_time_powers="nu^-1*n^-2",
            integrated_margin_powers="nu^1*eta^2*n^2",
            integrated_constant_powers="nu^1*n^-2",
            l2_radius_squared_powers="nu^2*eta^2*n^-1",
            exact_margin=("Qcal_nu(u_n)-theta*r_+(u_n)^2=b_n^2*n^2*F_(theta,eta)(V_n)"),
        ),
        storage_class=LocalBallStorageClass(
            functional_domain="smooth_mean_zero_divergence_free_fixed_torus_states",
            one_functional_independent_of_frequency=True,
            one_ball_radius="R_star>0",
            envelope="M_Z(R_star)=sup_(smooth_w:||w||_2<=R_star)|Z(w)|<infinity",
            endpoint_radius_squared="R_n^2=nu^2*eta^2*norm_L2(W)^2/n",
            ball_entry_condition="R_n^2<=R_star^2",
            energy_identity="norm_L2(u_n(t))^2<=R_n^2",
            endpoint_difference="abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z(R_star)",
            no_continuity_or_differentiability_required=True,
            pointwise_finiteness_alone_sufficient=False,
        ),
        no_go=LocalizedDangerousStorageNoGo(
            candidate_bound=(
                "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt"
                "<=plus_or_minus_[Z(u(T))-Z(u(0))]"
            ),
            quantifiers=(
                "for_every_theta<201_and_eta>3/(201-theta)_there_exists_one_fixed_"
                "compact_W_then_for_every_fixed_nu,lambda1>0_finite_C0>=0_R_star>0_"
                "and_single_frequency_independent_Z_with_M_Z(R_star)<infinity_all_"
                "sufficiently_large_n_fail"
            ),
            threshold_dependence=(
                "n0_depends_on_v,theta,eta,W,nu,lambda1,C0,Z,R_star,M_Z_and_analytic_constants"
            ),
            interval="T_n=c/(nu*n^2)",
            pointwise_r_bound="r(u_n(t))>=nu*eta*n^2*rho>0",
            lower_bound=("integral_candidate>=c*nu*eta^2*delta*n^2-C0*c*nu*lambda1^2/n^2"),
            either_endpoint_orientation_refuted=True,
            arbitrary_locally_bounded_quadratic_coefficient_refuted=True,
            result_status="analytic_theorem_with_machine_replayed_source_and_covariance",
        ),
        truth_boundary=TruthBoundary(
            periodic_source_replayed=True,
            periodic_pressure_source_zero_mode_replayed=True,
            localized_covariance_machine_replayed=True,
            periodic_to_compact_localization_analytic=True,
            expanding_torus_pressure_limit_analytic=True,
            uniform_local_interval_analytic=True,
            finite_compact_witness_constructed=False,
            numerical_localization_scale_certified=False,
            numerical_pressure_convergence_rate_certified=False,
            numerical_common_interval_certified=False,
            true_three_dimensional_periodic_trajectory=True,
            dangerous_region_locally_L2_bounded_storage_refuted=True,
            arbitrary_quadratic_locally_L2_bounded_storage_refuted=True,
            storage_unbounded_on_every_local_L2_ball_refuted=False,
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
            verdict="LOCALIZED_DANGEROUS_LOCAL_L2_BALL_STORAGE_NO_GO_ONLY",
        ),
    )


def mathematical_digest(
    payload: PressureRiccatiLocalizedDangerousMathematicalPayload,
) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_localized_dangerous_storage_no_go() -> (
    PressureRiccatiLocalizedDangerousStorageNoGoCertificate
):
    payload = _build_mathematical_payload()
    return PressureRiccatiLocalizedDangerousStorageNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-localized-dangerous-storage-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def _ceil_fraction(value: ExactScalar) -> PositiveInteger:
    quotient, remainder = divmod(value.numerator, value.denominator)
    return quotient if remainder == 0 else quotient + 1


def exact_localized_scaling_values(
    parameters: LocalizedScalingParameters,
) -> LocalizedScalingValues:
    theta = parameters.theta
    eta = parameters.eta
    viscosity = parameters.viscosity
    frequency = parameters.frequency
    values = parameters.observables
    amplitude = viscosity * eta * frequency
    jacobian = Fraction(1, frequency**3)
    kinetic = amplitude**2 * jacobian * values.kinetic_energy
    enstrophy = amplitude**2 / frequency * values.enstrophy
    palinstrophy = amplitude**2 * frequency * values.palinstrophy
    stretching = amplitude**3 * values.stretching
    r = stretching / enstrophy
    pressure_numerator = amplitude**4 * frequency * values.pressure_numerator
    viscous_numerator = amplitude**3 * frequency**2 * values.viscous_numerator
    h = values.pressure_numerator / values.enstrophy
    source_r = values.stretching / values.enstrophy
    g = values.viscous_numerator / values.enstrophy + (
        source_r * values.palinstrophy / values.enstrophy
    )
    qcal = amplitude**2 * frequency**2 * (h + g / eta)
    r_squared = r**2
    candidate_margin = qcal - theta * r_squared
    integrated_margin = candidate_margin / (viscosity * frequency**2)
    integrated_constant = parameters.c0 * viscosity * parameters.lambda1**2 / frequency**2
    radius_squared = 2 * kinetic
    ball_floor = max(
        1,
        _ceil_fraction(
            2 * viscosity**2 * eta**2 * values.kinetic_energy / parameters.storage_radius_squared
        ),
    )
    return LocalizedScalingValues(
        domain_jacobian=ExactRational.from_fraction(jacobian),
        physical_amplitude=ExactRational.from_fraction(amplitude),
        physical_kinetic_energy=ExactRational.from_fraction(kinetic),
        physical_enstrophy=ExactRational.from_fraction(enstrophy),
        physical_palinstrophy=ExactRational.from_fraction(palinstrophy),
        physical_stretching=ExactRational.from_fraction(stretching),
        physical_r=ExactRational.from_fraction(r),
        physical_pressure_numerator=ExactRational.from_fraction(pressure_numerator),
        physical_viscous_numerator=ExactRational.from_fraction(viscous_numerator),
        physical_qcal=ExactRational.from_fraction(qcal),
        physical_r_positive_part_squared=ExactRational.from_fraction(r_squared),
        physical_candidate_margin=ExactRational.from_fraction(candidate_margin),
        integrated_margin_per_rescaled_time=ExactRational.from_fraction(integrated_margin),
        integrated_constant_per_rescaled_time=ExactRational.from_fraction(integrated_constant),
        l2_radius_squared=ExactRational.from_fraction(radius_squared),
        storage_radius_squared=ExactRational.from_fraction(parameters.storage_radius_squared),
        ball_entry_floor=ball_floor,
        inside_storage_ball=radius_squared <= parameters.storage_radius_squared,
    )


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_source_evidence(root: Path) -> None:
    stored_source = (
        dangerous.PressureRiccatiDangerousSubquadraticStorageNoGoCertificate.model_validate_json(
            (root / SOURCE_CERTIFICATE_PATH).read_text()
        )
    )
    if stored_source != _authenticated_source_packet():
        raise ValueError("stored dangerous-subquadratic source does not match reconstruction")
    dangerous.verify_pressure_riccati_dangerous_subquadratic_evidence_summary(
        root, root / SOURCE_SUMMARY_PATH
    )


def build_pressure_riccati_localized_dangerous_evidence_summary(
    root: Path,
) -> PressureRiccatiLocalizedDangerousEvidenceSummary:
    _verify_source_evidence(root)
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[6][1]
    stored_certificate = (
        PressureRiccatiLocalizedDangerousStorageNoGoCertificate.model_validate_json(
            certificate_path.read_text()
        )
    )
    if stored_certificate != build_pressure_riccati_localized_dangerous_storage_no_go():
        raise ValueError("stored localized dangerous certificate does not match reconstruction")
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
    return PressureRiccatiLocalizedDangerousEvidenceSummary(
        schema_version="pressure-riccati-localized-dangerous-storage-no-go-summary-v1",
        scope="dangerous_region_locally_L2_bounded_endpoint_storage_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        evidence_kind="analytic_theorem_with_machine_replayed_source_and_covariance",
        conclusion=(
            "for_theta<201_no_fixed_endpoint_storage_uniformly_bounded_on_one_local_"
            "L2_ball_repairs_the_dangerous_region_bound"
        ),
        next_gate="derivative_sensitive_or_history_storage_with_true_pressure_Tao_filter",
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_localized_dangerous_evidence_summary(
    root: Path,
    summary_path: Path,
) -> PressureRiccatiLocalizedDangerousEvidenceSummary:
    stored = PressureRiccatiLocalizedDangerousEvidenceSummary.model_validate_json(
        summary_path.read_text()
    )
    rebuilt = build_pressure_riccati_localized_dangerous_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("localized dangerous evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_pressure_riccati_localized_dangerous_storage_no_go().model_dump_json(indent=2) + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_riccati_localized_dangerous_evidence_summary(root).model_dump_json(indent=2)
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
        verify_pressure_riccati_localized_dangerous_evidence_summary(
            arguments.root, arguments.summary
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
