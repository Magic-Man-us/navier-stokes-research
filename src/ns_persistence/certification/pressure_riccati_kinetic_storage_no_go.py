from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous
from ns_persistence.certification import pressure_riccati_turnover_window_no_go as turnover

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source",
    "source_certificate",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SOURCE_MATHEMATICAL_SHA256: Sha256Digest = (
    "e41ebb884755c0ec46fb77ad093ac4724df5a529b9f53d9d74152b28a2995b61"
)
INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256: Sha256Digest = (
    "bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67"
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "scaling",
    "initial_values",
    "local_heat_limit",
    "storage_class",
    "no_go",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_kinetic_storage_no_go.py",
    ),
    (
        "source_certificate",
        "research/runs/pressure-riccati-turnover-window-no-go/"
        "pressure-riccati-turnover-window-no-go.json",
    ),
    ("proof", "proofs/pressure-riccati-kinetic-storage-no-go.md"),
    ("research_record", "research/pressure-riccati-kinetic-storage-no-go.md"),
    (
        "evidence_readme",
        "research/runs/pressure-riccati-kinetic-storage-no-go/README.md",
    ),
    (
        "certificate",
        "research/runs/pressure-riccati-kinetic-storage-no-go/"
        "pressure-riccati-kinetic-storage-no-go.json",
    ),
    ("test", "tests/test_pressure_riccati_kinetic_storage_no_go.py"),
)


class _StorageModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_StorageModel):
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


class SourcePacketCertificate(_StorageModel):
    source_schema: Literal["pressure-riccati-turnover-window-no-go-v1"]
    source_mathematical_sha256: Sha256Digest
    instantaneous_source_mathematical_sha256: Sha256Digest
    true_three_dimensional_periodic_trajectory: Literal[True]
    negative_branch_certified: Literal[True]
    exact_values_reconstructed_from_authenticated_fourier_source: Literal[True]

    @model_validator(mode="after")
    def authenticated_source(self) -> Self:
        source = _authenticated_source_packet()
        if self.source_mathematical_sha256 != SOURCE_MATHEMATICAL_SHA256:
            raise ValueError("kinetic-storage source digest drifted")
        if source.mathematical_sha256 != self.source_mathematical_sha256:
            raise ValueError("turnover-window source packet changed")
        instantaneous_source = _authenticated_instantaneous_packet()
        if (
            self.instantaneous_source_mathematical_sha256
            != INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256
            or instantaneous_source.mathematical_sha256
            != self.instantaneous_source_mathematical_sha256
        ):
            raise ValueError("instantaneous Fourier source packet changed")
        if not (
            source.truth_boundary.true_three_dimensional_periodic_trajectory
            and source.no_go.unweighted_integral_failure
        ):
            raise ValueError("turnover-window source packet lost its scope")
        return self


@cache
def _authenticated_source_packet() -> turnover.PressureRiccatiTurnoverWindowNoGoCertificate:
    return turnover.build_pressure_riccati_turnover_window_no_go()


@cache
def _authenticated_instantaneous_packet() -> instantaneous.PressureRiccatiDepletionNoGoCertificate:
    source = instantaneous.build_pressure_riccati_depletion_no_go()
    turnover_source = _authenticated_source_packet()
    if turnover_source.source.source_mathematical_sha256 != source.mathematical_sha256:
        raise ValueError("turnover-window packet does not authenticate the Fourier source")
    return source


class HeatLayerScalingCertificate(_StorageModel):
    physical_solution: Literal["u_(a,n)(t,x)=a*V^eta(nu*n^2*t,n*x)"]
    heat_layer_parameter: Literal["eta=a/(nu*n)"]
    rescaled_equation: Literal["V_s=Delta(V)+eta*N(V)"]
    rescaled_initial_datum: Literal["V(0)=-v"]
    frequency_domain: Literal["n_is_a_positive_integer"]
    integer_cover_preserves_torus_integrals: Literal[True]
    kinetic_energy_powers: Literal["a^2*n^0"]
    enstrophy_powers: Literal["a^2*n^2"]
    palinstrophy_powers: Literal["a^2*n^4"]
    stretching_powers: Literal["a^3*n^3"]
    r_powers: Literal["a^1*n^1"]
    pressure_numerator_powers: Literal["a^4*n^4"]
    viscous_numerator_powers: Literal["a^3*n^5"]
    pressure_qcal_powers: Literal["a^2*n^2"]
    viscous_qcal_powers: Literal["nu*a*n^3"]
    physical_time_powers: Literal["nu^-1*n^-2"]
    integrated_pressure_powers: Literal["a^2*nu^-1*n^0"]
    integrated_viscous_powers: Literal["a^1*n^1"]
    integrated_constant_powers: Literal["nu^1*n^-2"]
    h_definition: Literal["H(V)=Q_p(V)/E(V)"]
    g_definition: Literal["G(V)=Q_nu(V)/E(V)+r(V)*P(V)/E(V)"]
    exact_qcal_split: Literal["Qcal_nu(u)=a^2*n^2*H(V)+nu*a*n^3*G(V)"]


class NegativeHeatInitialValues(_StorageModel):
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
        expected = _reconstruct_negative_heat_initial_values()
        derived = (
            self.stretching.as_fraction() / self.enstrophy.as_fraction(),
            self.pressure_numerator.as_fraction() / self.enstrophy.as_fraction(),
            self.viscous_numerator.as_fraction() / self.enstrophy.as_fraction()
            + self.r.as_fraction() * self.palinstrophy.as_fraction() / self.enstrophy.as_fraction(),
        )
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
        if observed != expected or derived != expected[6:]:
            raise ValueError("negative heat-layer values drifted")
        return self


@cache
def _reconstruct_negative_heat_initial_values() -> tuple[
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
    negative_stretching = -source_values[2]
    pressure_numerator = source_values[3]
    negative_viscous_numerator = -source_values[4]
    negative_r = negative_stretching / enstrophy
    negative_h = pressure_numerator / enstrophy
    negative_g = negative_viscous_numerator / enstrophy + negative_r * palinstrophy / enstrophy
    return (
        kinetic_energy,
        enstrophy,
        palinstrophy,
        negative_stretching,
        pressure_numerator,
        negative_viscous_numerator,
        negative_r,
        negative_h,
        negative_g,
    )


class LocalHeatLimitStatement(_StorageModel):
    solution_class: Literal["unique_H^5_strong_solutions_hence_classical"]
    limit_solution: Literal["V^0(s)=exp(s*Delta)(-v)"]
    common_rescaled_interval_exists: Literal[True]
    convergence_topology: Literal["C([0,c];H^3(T^3))"]
    convergence_mechanism: Literal["uniform_H^5_bound_and_Duhamel_or_H^3_difference_estimate"]
    uniform_negative_r: Literal[True]
    uniform_positive_g: Literal[True]
    uniform_positive_h: Literal[True]
    uniform_bounded_h: Literal[True]
    denominator_stays_positive: Literal[True]
    uniform_constant_definition: Literal[
        "rho,g,h>0_and_Hbar<infinity_uniform_for_0<=eta<=eta0_and_0<=s<=c"
    ]
    horizon_kind: Literal["existential_not_numerically_certified"]
    quantitative_rate_required: Literal[False]


class KineticBallStorageClass(_StorageModel):
    functional_domain: Literal["smooth_mean_zero_divergence_free_periodic_states"]
    kinetic_radius: Literal["R=a*norm_L2(v)"]
    bound: Literal["sup_(smooth_w:||w||_2<=R)|Z(w)|=M_Z(R)<infinity"]
    regularity_of_z_required: Literal["none"]
    energy_identity: Literal["norm_L2(u(t))<=norm_L2(u(0))=a*norm_L2(v)"]
    endpoint_difference_bound: Literal["abs(Z(u(T))-Z(u(0)))<=2*M_Z(R)"]
    weakest_sequence_condition: Literal["abs(endpoint_credit)=o(n)"]


class KineticStorageNoGo(_StorageModel):
    candidate_bound: Literal[
        "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt<=plus_or_minus_[Z(u(T))-Z(u(0))]"
    ]
    quantifiers: Literal[
        "for_fixed_a,nu,lambda1>0_every_finite_theta_and_fixed_finite_C0>=0_and_every_"
        "single_Z_bounded_on_the_fixed_L2_ball_all_sufficiently_large_integers_n_"
        "violate_the_bound"
    ]
    threshold_dependence: Literal["n0=n0(a,nu,lambda1,C0,Z,M_Z(R),v)"]
    interval: Literal["T_n=c/(nu*n^2)"]
    pointwise_sign: Literal["r_+(u_(a,n)(t))=0_on_[0,T_n]"]
    lower_bound: Literal[
        "integral_candidate>=c*a^2*h/nu+c*a*g*n-C0*c*nu*lambda1^2/n^2_"
        "tends_to_positive_infinity_linearly_in_n"
    ]
    either_endpoint_orientation_refuted: Literal[True]
    no_differentiability_of_storage_required: Literal[True]
    result_status: Literal["proven_from_exact_covariance_and_standard_local_heat_limit"]


class TruthBoundary(_StorageModel):
    exact_same_torus_integer_covariance_certified: Literal[True]
    exact_negative_source_sign_certified: Literal[True]
    standard_local_heat_limit_explicit: Literal[True]
    true_three_dimensional_periodic_trajectory: Literal[True]
    literal_all_state_storage_bound_refuted: Literal[True]
    dangerous_region_only_storage_bound_refuted: Literal[False]
    frequency_sensitive_storage_refuted: Literal[False]
    storage_unbounded_on_fixed_l2_balls_refuted: Literal[False]
    general_history_term_refuted: Literal[False]
    fixed_positive_physical_horizon_refuted: Literal[False]
    tao_averaged_equation_discriminator_identified: Literal[False]
    global_regularity_certified: Literal[False]
    finite_time_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["KINETIC_BALL_STORAGE_PRESSURE_RICCATI_NO_GO_ONLY"]


class PressureRiccatiKineticStorageMathematicalPayload(_StorageModel):
    source: SourcePacketCertificate
    scaling: HeatLayerScalingCertificate
    initial_values: NegativeHeatInitialValues
    local_heat_limit: LocalHeatLimitStatement
    storage_class: KineticBallStorageClass
    no_go: KineticStorageNoGo
    truth_boundary: TruthBoundary


class PressureRiccatiKineticStorageNoGoCertificate(
    PressureRiccatiKineticStorageMathematicalPayload
):
    schema_version: Literal["pressure-riccati-kinetic-storage-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiKineticStorageMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("kinetic-storage mathematical payload digest mismatch")
        return self


class NegativeHeatLayerValues(_StorageModel):
    amplitude: ExactRational
    viscosity: ExactRational
    frequency: PositiveInteger
    c0: ExactRational
    lambda1: ExactRational
    eta: ExactRational
    physical_r: ExactRational
    physical_r_positive_part_squared: ExactRational
    physical_pressure_qcal: ExactRational
    physical_viscous_qcal: ExactRational
    integrated_pressure_per_rescaled_time: ExactRational
    integrated_viscous_per_rescaled_time: ExactRational
    integrated_constant_per_rescaled_time: ExactRational
    kinetic_energy_per_volume: ExactRational


class EvidenceArtifact(_StorageModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiKineticStorageEvidenceSummary(_StorageModel):
    schema_version: Literal["pressure-riccati-kinetic-storage-no-go-summary-v1"]
    scope: Literal["kinetic_ball_bounded_endpoint_storage_no_go_only"]
    artifacts: tuple[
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
        "the_literal_all_state_pressure_riccati_bound_cannot_be_repaired_by_any_fixed_"
        "endpoint_storage_bounded_on_the_relevant_L2_ball"
    ]
    next_gate: Literal["dangerous_region_frequency_sensitive_or_history_dependent_corrector"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("kinetic-storage artifact roles or paths drifted")
        return self


def _build_mathematical_payload() -> PressureRiccatiKineticStorageMathematicalPayload:
    return PressureRiccatiKineticStorageMathematicalPayload(
        source=SourcePacketCertificate(
            source_schema="pressure-riccati-turnover-window-no-go-v1",
            source_mathematical_sha256=SOURCE_MATHEMATICAL_SHA256,
            instantaneous_source_mathematical_sha256=(INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256),
            true_three_dimensional_periodic_trajectory=True,
            negative_branch_certified=True,
            exact_values_reconstructed_from_authenticated_fourier_source=True,
        ),
        scaling=HeatLayerScalingCertificate(
            physical_solution="u_(a,n)(t,x)=a*V^eta(nu*n^2*t,n*x)",
            heat_layer_parameter="eta=a/(nu*n)",
            rescaled_equation="V_s=Delta(V)+eta*N(V)",
            rescaled_initial_datum="V(0)=-v",
            frequency_domain="n_is_a_positive_integer",
            integer_cover_preserves_torus_integrals=True,
            kinetic_energy_powers="a^2*n^0",
            enstrophy_powers="a^2*n^2",
            palinstrophy_powers="a^2*n^4",
            stretching_powers="a^3*n^3",
            r_powers="a^1*n^1",
            pressure_numerator_powers="a^4*n^4",
            viscous_numerator_powers="a^3*n^5",
            pressure_qcal_powers="a^2*n^2",
            viscous_qcal_powers="nu*a*n^3",
            physical_time_powers="nu^-1*n^-2",
            integrated_pressure_powers="a^2*nu^-1*n^0",
            integrated_viscous_powers="a^1*n^1",
            integrated_constant_powers="nu^1*n^-2",
            h_definition="H(V)=Q_p(V)/E(V)",
            g_definition="G(V)=Q_nu(V)/E(V)+r(V)*P(V)/E(V)",
            exact_qcal_split="Qcal_nu(u)=a^2*n^2*H(V)+nu*a*n^3*G(V)",
        ),
        initial_values=NegativeHeatInitialValues(
            normalization="every_integral_is_divided_by_volume_(2pi)^3",
            kinetic_energy=ExactRational.from_fraction(
                _reconstruct_negative_heat_initial_values()[0]
            ),
            enstrophy=ExactRational.from_fraction(_reconstruct_negative_heat_initial_values()[1]),
            palinstrophy=ExactRational.from_fraction(
                _reconstruct_negative_heat_initial_values()[2]
            ),
            stretching=ExactRational.from_fraction(_reconstruct_negative_heat_initial_values()[3]),
            pressure_numerator=ExactRational.from_fraction(
                _reconstruct_negative_heat_initial_values()[4]
            ),
            viscous_numerator=ExactRational.from_fraction(
                _reconstruct_negative_heat_initial_values()[5]
            ),
            r=ExactRational.from_fraction(_reconstruct_negative_heat_initial_values()[6]),
            h=ExactRational.from_fraction(_reconstruct_negative_heat_initial_values()[7]),
            g=ExactRational.from_fraction(_reconstruct_negative_heat_initial_values()[8]),
        ),
        local_heat_limit=LocalHeatLimitStatement(
            solution_class="unique_H^5_strong_solutions_hence_classical",
            limit_solution="V^0(s)=exp(s*Delta)(-v)",
            common_rescaled_interval_exists=True,
            convergence_topology="C([0,c];H^3(T^3))",
            convergence_mechanism=("uniform_H^5_bound_and_Duhamel_or_H^3_difference_estimate"),
            uniform_negative_r=True,
            uniform_positive_g=True,
            uniform_positive_h=True,
            uniform_bounded_h=True,
            denominator_stays_positive=True,
            uniform_constant_definition=(
                "rho,g,h>0_and_Hbar<infinity_uniform_for_0<=eta<=eta0_and_0<=s<=c"
            ),
            horizon_kind="existential_not_numerically_certified",
            quantitative_rate_required=False,
        ),
        storage_class=KineticBallStorageClass(
            functional_domain="smooth_mean_zero_divergence_free_periodic_states",
            kinetic_radius="R=a*norm_L2(v)",
            bound="sup_(smooth_w:||w||_2<=R)|Z(w)|=M_Z(R)<infinity",
            regularity_of_z_required="none",
            energy_identity="norm_L2(u(t))<=norm_L2(u(0))=a*norm_L2(v)",
            endpoint_difference_bound="abs(Z(u(T))-Z(u(0)))<=2*M_Z(R)",
            weakest_sequence_condition="abs(endpoint_credit)=o(n)",
        ),
        no_go=KineticStorageNoGo(
            candidate_bound=(
                "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt"
                "<=plus_or_minus_[Z(u(T))-Z(u(0))]"
            ),
            quantifiers=(
                "for_fixed_a,nu,lambda1>0_every_finite_theta_and_fixed_finite_C0>=0_and_"
                "every_single_Z_bounded_on_the_fixed_L2_ball_all_sufficiently_large_"
                "integers_n_violate_the_bound"
            ),
            threshold_dependence="n0=n0(a,nu,lambda1,C0,Z,M_Z(R),v)",
            interval="T_n=c/(nu*n^2)",
            pointwise_sign="r_+(u_(a,n)(t))=0_on_[0,T_n]",
            lower_bound=(
                "integral_candidate>=c*a^2*h/nu+c*a*g*n-C0*c*nu*lambda1^2/n^2_"
                "tends_to_positive_infinity_linearly_in_n"
            ),
            either_endpoint_orientation_refuted=True,
            no_differentiability_of_storage_required=True,
            result_status="proven_from_exact_covariance_and_standard_local_heat_limit",
        ),
        truth_boundary=TruthBoundary(
            exact_same_torus_integer_covariance_certified=True,
            exact_negative_source_sign_certified=True,
            standard_local_heat_limit_explicit=True,
            true_three_dimensional_periodic_trajectory=True,
            literal_all_state_storage_bound_refuted=True,
            dangerous_region_only_storage_bound_refuted=False,
            frequency_sensitive_storage_refuted=False,
            storage_unbounded_on_fixed_l2_balls_refuted=False,
            general_history_term_refuted=False,
            fixed_positive_physical_horizon_refuted=False,
            tao_averaged_equation_discriminator_identified=False,
            global_regularity_certified=False,
            finite_time_blowup_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="KINETIC_BALL_STORAGE_PRESSURE_RICCATI_NO_GO_ONLY",
        ),
    )


def mathematical_digest(payload: PressureRiccatiKineticStorageMathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_kinetic_storage_no_go() -> PressureRiccatiKineticStorageNoGoCertificate:
    payload = _build_mathematical_payload()
    return PressureRiccatiKineticStorageNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-kinetic-storage-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def exact_negative_heat_layer_values(
    amplitude: ExactScalar,
    viscosity: ExactScalar,
    frequency: PositiveInteger,
    c0: ExactScalar,
    lambda1: ExactScalar,
) -> NegativeHeatLayerValues:
    for name, value in (
        ("amplitude", amplitude),
        ("viscosity", viscosity),
        ("C0", c0),
        ("lambda1", lambda1),
    ):
        if not isinstance(value, Fraction):
            raise ValueError(f"{name} must be an exact Fraction")
    if amplitude <= 0:
        raise ValueError("amplitude must be positive")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    if isinstance(frequency, bool) or not isinstance(frequency, int) or frequency < 1:
        raise ValueError("frequency must be positive")
    if c0 < 0:
        raise ValueError("C0 must be nonnegative")
    if lambda1 <= 0:
        raise ValueError("lambda1 must be positive")
    initial = _reconstruct_negative_heat_initial_values()
    kinetic_energy, negative_r, negative_h, negative_g = (
        initial[0],
        initial[6],
        initial[7],
        initial[8],
    )
    eta = amplitude / (viscosity * frequency)
    return NegativeHeatLayerValues(
        amplitude=ExactRational.from_fraction(amplitude),
        viscosity=ExactRational.from_fraction(viscosity),
        frequency=frequency,
        c0=ExactRational.from_fraction(c0),
        lambda1=ExactRational.from_fraction(lambda1),
        eta=ExactRational.from_fraction(eta),
        physical_r=ExactRational.from_fraction(negative_r * amplitude * frequency),
        physical_r_positive_part_squared=ExactRational.from_fraction(Fraction()),
        physical_pressure_qcal=ExactRational.from_fraction(
            negative_h * amplitude**2 * frequency**2
        ),
        physical_viscous_qcal=ExactRational.from_fraction(
            negative_g * viscosity * amplitude * frequency**3
        ),
        integrated_pressure_per_rescaled_time=ExactRational.from_fraction(
            negative_h * amplitude**2 / viscosity
        ),
        integrated_viscous_per_rescaled_time=ExactRational.from_fraction(
            negative_g * amplitude * frequency
        ),
        integrated_constant_per_rescaled_time=ExactRational.from_fraction(
            c0 * viscosity * lambda1**2 / frequency**2
        ),
        kinetic_energy_per_volume=ExactRational.from_fraction(kinetic_energy * amplitude**2),
    )


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_pressure_riccati_kinetic_storage_evidence_summary(
    root: Path,
) -> PressureRiccatiKineticStorageEvidenceSummary:
    source_path = root / EXPECTED_EVIDENCE_ARTIFACTS[1][1]
    stored_source = turnover.PressureRiccatiTurnoverWindowNoGoCertificate.model_validate_json(
        source_path.read_text()
    )
    if stored_source != _authenticated_source_packet():
        raise ValueError("stored turnover-window source does not match reconstruction")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[5][1]
    stored_certificate = PressureRiccatiKineticStorageNoGoCertificate.model_validate_json(
        certificate_path.read_text()
    )
    if stored_certificate != build_pressure_riccati_kinetic_storage_no_go():
        raise ValueError("stored kinetic-storage certificate does not match reconstruction")
    artifacts = cast(
        tuple[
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
    return PressureRiccatiKineticStorageEvidenceSummary(
        schema_version="pressure-riccati-kinetic-storage-no-go-summary-v1",
        scope="kinetic_ball_bounded_endpoint_storage_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "the_literal_all_state_pressure_riccati_bound_cannot_be_repaired_by_any_"
            "fixed_endpoint_storage_bounded_on_the_relevant_L2_ball"
        ),
        next_gate="dangerous_region_frequency_sensitive_or_history_dependent_corrector",
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_kinetic_storage_evidence_summary(
    root: Path, summary_path: Path
) -> PressureRiccatiKineticStorageEvidenceSummary:
    stored = PressureRiccatiKineticStorageEvidenceSummary.model_validate_json(
        summary_path.read_text()
    )
    rebuilt = build_pressure_riccati_kinetic_storage_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("kinetic-storage evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_pressure_riccati_kinetic_storage_no_go().model_dump_json(indent=2) + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_riccati_kinetic_storage_evidence_summary(root).model_dump_json(indent=2)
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
        verify_pressure_riccati_kinetic_storage_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
