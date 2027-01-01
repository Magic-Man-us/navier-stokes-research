from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import factorial, gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type DependencyRole = Literal[
    "b181_python_source",
    "b181_proof",
    "b181_certificate",
    "b181_summary",
    "compact_positive_stretching_proof",
    "localized_critical_scaling_proof",
]
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "research_design_review",
    "evidence_readme",
    "certificate",
]
type ExecutionClosureRole = Literal[
    "ns_persistence_package_init",
    "certification_package_init",
    "genuinely_3d_module",
    "intervals_module",
    "local_persistence_module",
    "diagnostics_module",
    "lattice_module",
    "mode_networks_module",
    "models_module",
    "optimizers_module",
    "sparse_diagnostics_module",
    "spectral_module",
    "triads_module",
    "types_module",
]
type ProjectModuleName = Literal[
    "ns_persistence",
    "ns_persistence.certification",
    "ns_persistence.certification.genuinely_3d",
    "ns_persistence.certification.intervals",
    "ns_persistence.certification.local_persistence",
    "ns_persistence.diagnostics",
    "ns_persistence.lattice",
    "ns_persistence.mode_networks",
    "ns_persistence.models",
    "ns_persistence.optimizers",
    "ns_persistence.sparse_diagnostics",
    "ns_persistence.spectral",
    "ns_persistence.triads",
    "ns_persistence.types",
]
type Monomial = tuple[int, int, int]
type Polynomial = dict[Monomial, Fraction]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]
type PolynomialMatrix = tuple[PolynomialVector, PolynomialVector, PolynomialVector]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B181_COMMIT: Literal["1724501e0632746f82e92af7d80a609271f6ce8f"] = (
    "1724501e0632746f82e92af7d80a609271f6ce8f"
)
COMPACT_PROFILE_COMMIT: Literal["fe48523c724044622ad7f23ff6b12cc880affe14"] = (
    "fe48523c724044622ad7f23ff6b12cc880affe14"
)
CRITICAL_SCALING_COMMIT: Literal["b259cf8cbc44849e36f41ba172c145bce642fd81"] = (
    "b259cf8cbc44849e36f41ba172c145bce642fd81"
)

CONCENTRATION: Literal[10_000_000] = 10_000_000
EXP_SERIES_ORDER: Literal[40] = 40
PI_LOWER: Literal[3] = 3
PI_UPPER: Literal[4] = 4
W_COEFFICIENT_CAP: Literal[40] = 40
VORTICITY_COEFFICIENT_CAP: Literal[880] = 880
GRAD_VORTICITY_COEFFICIENT_CAP: Literal[31_680] = 31_680
GRAD_W_COEFFICIENT_CAP: Literal[1320] = 1320

EUCLIDEAN_ENSTROPHY_RATIO = Fraction(87_129, 65_536)
EUCLIDEAN_DISSIPATION_RATIO = Fraction(1_316_919, 32_768)
EUCLIDEAN_STRETCHING_RATIO = Fraction(185, 7776)
EUCLIDEAN_KINETIC_RATIO = Fraction(8013, 65_536)
IDEAL_XI_RATIONAL = Fraction(
    177_009_501_798_029_142_866_914_181_120_000,
    254_051_444_187_062_923_611_805_981_900_241_552_808_587_289,
)
IDEAL_XI_H_RATIONAL = Fraction(
    177_009_501_798_029_142_866_914_181_120_000,
    353_142_848_046_167_144_634_886_775_570_590_434_067_623_363,
)
RELATIVE_LOWER = Fraction(99, 100)
RELATIVE_UPPER = Fraction(101, 100)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b181_python_source",
        "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
        "ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef",
    ),
    (
        "b181_proof",
        "proofs/b181-kinetic-contact-exclusion.md",
        "23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7",
    ),
    (
        "b181_certificate",
        "research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json",
        "c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d",
    ),
    (
        "b181_summary",
        "research/runs/b181-kinetic-contact-exclusion/b181-summary.json",
        "33f6a8245d16db2a3378e6e7a389259d1e38c4bee410b046160d6d7960a32c08",
    ),
    (
        "compact_positive_stretching_proof",
        "proofs/stretching-envelope-variational-dichotomy.md",
        "d1217c83020ec91e55c8213c77373feeedfc9867021da412239a0e738674dbed",
    ),
    (
        "localized_critical_scaling_proof",
        "proofs/stationary-sequence-compactness-tail.md",
        "884d912f994870fcaae1ddc7f8b7e0511064ed3040947a0e83ff7200decfa7f4",
    ),
)

EXPECTED_EXECUTION_CLOSURE: tuple[tuple[ExecutionClosureRole, ProjectModuleName, str, str], ...] = (
    (
        "ns_persistence_package_init",
        "ns_persistence",
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "certification_package_init",
        "ns_persistence.certification",
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "genuinely_3d_module",
        "ns_persistence.certification.genuinely_3d",
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "intervals_module",
        "ns_persistence.certification.intervals",
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "local_persistence_module",
        "ns_persistence.certification.local_persistence",
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "diagnostics_module",
        "ns_persistence.diagnostics",
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "lattice_module",
        "ns_persistence.lattice",
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "mode_networks_module",
        "ns_persistence.mode_networks",
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "models_module",
        "ns_persistence.models",
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "optimizers_module",
        "ns_persistence.optimizers",
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "sparse_diagnostics_module",
        "ns_persistence.sparse_diagnostics",
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
    (
        "spectral_module",
        "ns_persistence.spectral",
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "triads_module",
        "ns_persistence.triads",
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "types_module",
        "ns_persistence.types",
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)

PROMOTED_ARTIFACT_PATHS = (
    "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
    "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md",
    "research/b182-one-peak-periodized-gaussian-ray-optimum.md",
    "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/README.md",
    (
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/"
        "b182-one-peak-periodized-gaussian-ray-optimum.json"
    ),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class DependencyArtifact(StrictCertificateModel):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class ExecutionClosureArtifact(StrictCertificateModel):
    role: ExecutionClosureRole
    module: ProjectModuleName
    path: ArtifactPath
    sha256: Sha256Digest


class SummaryArtifactReplay(StrictCertificateModel):
    role: Literal["python_source", "proof", "evidence_readme", "certificate"]
    path: ArtifactPath
    sha256: Sha256Digest


class B181TruthReplay(StrictCertificateModel):
    exact_kinetic_budget_chain_certified: Literal[True]
    exact_positive_amplitude_translation_orbit_exclusion_certified: Literal[True]
    b180_pair_forward_preimage_excluded: Literal[True]
    first_crossing_needed: Literal[False]
    nonnegative_gap_excluded_on_entire_certified_orbit_only: Literal[True]
    zero_or_negative_production_orbit_points_addressed: Literal[True]
    all_shapes_or_all_states_excluded: Literal[False]
    reachability_elsewhere_certified_or_refuted: Literal[False]
    no_additional_cubic_estimate_used_in_b181_contact_chain: Literal[True]
    global_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal[
        "EXACT_KINETIC_BUDGET_EXCLUSION_OF_CANONICAL_CONTACTS_ON_THE_B175_POSITIVE_AMPLITUDE_TRANSLATION_ORBIT_ONLY"
    ]


class B181CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b181-kinetic-contact-exclusion-v1"]
    source: dict[str, object]
    normalization: dict[str, object]
    kinetic_chain: dict[str, object]
    root_shape_bound: dict[str, object]
    ray_orbit_exclusion: dict[str, object]
    b180_pair_exclusion: dict[str, object]
    truth: B181TruthReplay
    mathematical_sha256: Sha256Digest


class B181SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b181-kinetic-contact-exclusion-summary-v1"]
    scope: Literal["b175_positive_amplitude_translation_orbit_only"]
    artifacts: tuple[
        SummaryArtifactReplay,
        SummaryArtifactReplay,
        SummaryArtifactReplay,
        SummaryArtifactReplay,
    ]
    mathematical_sha256: Sha256Digest
    orbit_contact_exclusion: object
    b180_pair_preimage_exclusion: object
    truth_boundary: B181TruthReplay


class SourceLedger(StrictCertificateModel):
    sealed_b181_commit: Literal["1724501e0632746f82e92af7d80a609271f6ce8f"]
    sealed_b181_tag: Literal["breakthrough-181-kinetic-contact-exclusion"]
    compact_profile_commit: Literal["fe48523c724044622ad7f23ff6b12cc880affe14"]
    critical_scaling_commit: Literal["b259cf8cbc44849e36f41ba172c145bce642fd81"]
    dependencies: tuple[DependencyArtifact, ...]
    execution_closure: tuple[ExecutionClosureArtifact, ...]
    every_dependency_byte_locked: Literal[True]
    b181_certificate_strictly_reparsed_with_local_models: Literal[True]
    b181_summary_strictly_reparsed_with_local_models: Literal[True]
    b181_summary_artifacts_rehashed: Literal[True]
    compact_profile_and_scaling_proofs_locked: Literal[True]
    every_executed_package_import_byte_locked: Literal[True]
    no_b181_runtime_import: Literal[True]
    b182_module_promoted_separately_from_execution_closure: Literal[True]

    @model_validator(mode="after")
    def exact_closures_hold(self) -> Self:
        dependencies = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if dependencies != EXPECTED_DEPENDENCIES:
            raise ValueError("the B182 dependency closure drifted")
        execution = tuple(
            (row.role, row.module, row.path, row.sha256) for row in self.execution_closure
        )
        if execution != EXPECTED_EXECUTION_CLOSURE:
            raise ValueError("the B182 execution closure drifted")
        return self


class CompactExistenceLedger(StrictCertificateModel):
    profile: Literal["W_in_Cc_infinity_R3_divW=0_E=e>0_S=s>0_D=d>0"]
    support: Literal["supp_W_subset_ball_Rsupp"]
    placement: Literal["V_lambda=lambda^(1/2)*W(lambda*(x-x0))_in_one_torus_chart"]
    threshold: Literal["lambda>max(Rsupp/pi,8*e^2*d/(pi^2*s^2))"]
    scaling: Literal["E=e_D=lambda^2*d_S=lambda^(3/2)*s"]
    xi_formula: Literal["Xi_D=lambda^2*pi^4*s^4/(64*e^4*d^2)"]
    zero_image_error: Literal[True]
    xi_strictly_greater_than_one: Literal[True]


class GaussianDefinitionLedger(StrictCertificateModel):
    l2_pairing: Literal["physical_torus_integral"]
    raw_fourier_coefficients: Literal["hat_f_k=V^(-1)*integral_T3_f*exp(-ikx)"]
    b181_unitary_coefficients: Literal["f_k=sqrt(V)*hat_f_k"]
    euclidean_unfolding_has_hidden_volume_factor: Literal[False]
    vector_potential: Literal["A=-(0,x^3*z^2,x^3*y^3*z^2)*exp(-abs(x)^2)"]
    euclidean_velocity: Literal["W=curl(A)"]
    concentration: Literal[10_000_000]
    periodized_potential: Literal["A_lambda=lambda^(-1/2)*sum_m_A(lambda*(x-x0+2*pi*m))"]
    periodized_velocity: Literal["V_lambda=curl(A_lambda)"]
    one_peak_meaning: Literal["one_periodized_Euclidean_packet_per_fundamental_cell"]
    unique_spatial_maximum_certified: Literal[False]
    smooth_real_periodic_divergence_free_mean_zero: Literal[True]


class PolynomialMajorantLedger(StrictCertificateModel):
    w_actual_l1: Literal[19]
    w_cap: Literal[40]
    w_degree: Literal[9]
    vorticity_actual_l1: Literal[146]
    vorticity_cap: Literal[880]
    vorticity_degree: Literal[10]
    grad_vorticity_actual_l1: Literal[1870]
    grad_vorticity_cap: Literal[31_680]
    grad_vorticity_degree: Literal[11]
    grad_w_actual_l1: Literal[236]
    grad_w_cap: Literal[1320]
    grad_w_degree: Literal[10]


class EuclideanInvariantLedger(StrictCertificateModel):
    kinetic_energy: Literal["h0=h_ratio*(pi/2)^(3/2)"]
    kinetic_energy_ratio: ExactRational
    enstrophy: Literal["e0=e_ratio*(pi/2)^(3/2)"]
    enstrophy_ratio: ExactRational
    dissipation: Literal["d0=d_ratio*(pi/2)^(3/2)"]
    dissipation_ratio: ExactRational
    stretching: Literal["s0=s_ratio*(pi/3)^(3/2)"]
    stretching_ratio: ExactRational
    stretching_positive: Literal[True]
    exact_polynomial_gaussian_calculus: Literal[True]

    @model_validator(mode="after")
    def exact_invariants_hold(self) -> Self:
        observed = (
            self.kinetic_energy_ratio.as_fraction(),
            self.enstrophy_ratio.as_fraction(),
            self.dissipation_ratio.as_fraction(),
            self.stretching_ratio.as_fraction(),
        )
        expected = (
            EUCLIDEAN_KINETIC_RATIO,
            EUCLIDEAN_ENSTROPHY_RATIO,
            EUCLIDEAN_DISSIPATION_RATIO,
            EUCLIDEAN_STRETCHING_RATIO,
        )
        if observed != expected:
            raise ValueError("the B182 Euclidean invariant ledger drifted")
        if not EUCLIDEAN_STRETCHING_RATIO > 0:
            raise ValueError("the B182 Euclidean stretching sign failed")
        return self


class TailLedger(StrictCertificateModel):
    quadratic_unfolding: Literal[
        "fix_m_and_sum_h=n-m_over_Z3_with_penalty_exp(-Lambda^2*abs(h)^2/2)"
    ]
    cubic_unfolding: Literal[
        "fix_m_and_sum_p=n-m_q=l-m_over_Z3xZ3_with_penalty_exp(-(abs(P)^2+abs(Q)^2+abs(P-Q)^2)/3)"
    ]
    pi_bounds: Literal["3<pi<4"]
    quadratic_shell_count: Literal["(2j+1)^3-(2j-1)^3=24j^2+2<=26j^2"]
    cubic_shell_count: Literal["(2j+1)^6-(2j-1)^6<=729j^6"]
    quadratic_penalty: Literal["exp(-18*lambda^2*j^2)"]
    cubic_penalty: Literal["exp(-12*lambda^2*j^2)"]
    exponential_series: Literal["exp(-T)<=40!/T^40"]
    exp_series_shell_bound: Literal["j^K*exp(-T*j^2)<=40!*j^(-(80-K))/T^40"]
    integral_test: Literal["sum_j>=1_j^(-p)<=1+1/(p-1)=p/(p-1)_for_p>1"]
    kinetic_energy_relative_tail_upper: ExactRational
    enstrophy_relative_tail_upper: ExactRational
    dissipation_relative_tail_upper: ExactRational
    stretching_relative_tail_upper: ExactRational
    kinetic_energy_relative_tail_below_one_percent: Literal[True]
    enstrophy_relative_tail_below_one_percent: Literal[True]
    dissipation_relative_tail_below_one_percent: Literal[True]
    stretching_relative_tail_below_one_percent: Literal[True]
    kinetic_energy_two_sided: Literal["99*lambda^(-2)*h0/100<=H_lambda<=101*lambda^(-2)*h0/100"]
    enstrophy_two_sided: Literal["99*e0/100<=e_lambda<=101*e0/100"]
    dissipation_two_sided: Literal["99*lambda^2*d0/100<=d_lambda<=101*lambda^2*d0/100"]
    stretching_two_sided: Literal["99*lambda^(3/2)*s0/100<=s_lambda<=101*lambda^(3/2)*s0/100"]
    stretching_positive: Literal[True]

    @model_validator(mode="after")
    def exact_tail_bounds_hold(self) -> Self:
        expected = _tail_relative_bounds()
        observed = (
            self.kinetic_energy_relative_tail_upper.as_fraction(),
            self.enstrophy_relative_tail_upper.as_fraction(),
            self.dissipation_relative_tail_upper.as_fraction(),
            self.stretching_relative_tail_upper.as_fraction(),
        )
        if observed != expected:
            raise ValueError("the B182 rational image-tail bounds drifted")
        if not all(value < Fraction(1, 100) for value in observed):
            raise ValueError("the B182 one-percent image-tail gates failed")
        return self


class XiLedger(StrictCertificateModel):
    ray_optimum: Literal["c_theta=4*nu*D/(3*S)"]
    necessary_observable: Literal["Xi_D=Theta(V)*D(V)/(2*E(V))"]
    quotient: Literal["Xi_D=pi^4*S^4/(64*E^4*D^2)"]
    xi_d_ideal_identity: Literal["Xi_D_ideal=lambda^2*q_D*pi"]
    q_d: ExactRational
    xi_h_observable: Literal["Xi_H=Theta(V)*E(V)/H(V)"]
    xi_h_quotient: Literal["Xi_H=pi^4*S^4/(32*E^2*D^3*H)"]
    xi_h_ideal_identity: Literal["Xi_H_ideal=lambda^2*q_H*pi"]
    q_h: ExactRational
    relative_lower: ExactRational
    relative_upper: ExactRational
    pi_lower: Literal[3]
    xi_d_certified_lower: ExactRational
    xi_d_certified_lower_strictly_greater_than_one: Literal[True]
    xi_h_certified_lower: ExactRational
    xi_h_certified_lower_strictly_greater_than_136: Literal[True]
    theta_lower: ExactRational
    theta_upper: ExactRational
    theta_strictly_between_1e_minus_14_and_one: Literal[True]

    @model_validator(mode="after")
    def exact_xi_gate_holds(self) -> Self:
        if self.q_d.as_fraction() != IDEAL_XI_RATIONAL:
            raise ValueError("the B182 ideal Xi rational drifted")
        if self.q_h.as_fraction() != IDEAL_XI_H_RATIONAL:
            raise ValueError("the B182 ideal Xi_H rational drifted")
        if self.relative_lower.as_fraction() != RELATIVE_LOWER:
            raise ValueError("the B182 lower relative factor drifted")
        if self.relative_upper.as_fraction() != RELATIVE_UPPER:
            raise ValueError("the B182 upper relative factor drifted")
        xi_d_lower = _certified_xi_d_lower()
        xi_h_lower = _certified_xi_h_lower()
        theta_lower, theta_upper = _certified_theta_bounds()
        if self.xi_d_certified_lower.as_fraction() != xi_d_lower:
            raise ValueError("the B182 certified Xi_D lower bound drifted")
        if self.xi_h_certified_lower.as_fraction() != xi_h_lower:
            raise ValueError("the B182 certified Xi_H lower bound drifted")
        if self.theta_lower.as_fraction() != theta_lower:
            raise ValueError("the B182 certified theta lower bound drifted")
        if self.theta_upper.as_fraction() != theta_upper:
            raise ValueError("the B182 certified theta upper bound drifted")
        if not xi_d_lower > 1:
            raise ValueError("the B182 Xi necessary gate did not pass")
        if not xi_h_lower > 136:
            raise ValueError("the B182 kinetic-energy gate did not pass")
        if not Fraction(1, 10**14) < theta_lower < theta_upper < 1:
            raise ValueError("the B182 theta interval gate failed")
        return self


class AlgebraicContactLedger(StrictCertificateModel):
    ray_optimal_state: Literal["u_star=c_theta*V_lambda"]
    ray_optimal_saturation: Literal["theta(u_star)=Theta(V_lambda)"]
    implicit_root: Literal["(1+z_star)*exp(-z_star)=Theta_with_unique_z_star>0"]
    root_upper_proof: Literal["g(100)<101*20!/100^20<1e-14<Theta_implies_z_star<100"]
    root_strict_upper: Literal[100]
    reference: Literal["E_ref=E_star*exp(-z_star)"]
    ratio: Literal["r_star=E_star/E_ref=exp(z_star)"]
    exact_gap_identity: Literal["F/C0=Theta*r_star-(1+z_star)=0"]
    kinetic_compatibility: Literal["E_ref/H_star=Xi_H/(1+z_star)>136/101>1"]
    static_algebraic_contact_certified: Literal[True]
    forward_preimage_or_first_contact_certified: Literal[False]


class PrimitiveFourierLedger(StrictCertificateModel):
    primitive_mode: Literal["k=(1,0,0)"]
    frequency: Literal["xi=1/lambda"]
    potential_component_factor: Literal["xi*(6-xi^2)*exp(-xi^2/4)"]
    exact_nonzero_gate: Literal["0<lambda^(-2)<6"]
    velocity_third_component_nonzero: Literal[True]
    nontrivial_isotropic_integer_replication_excluded: Literal[True]


class TruthBoundary(StrictCertificateModel):
    compact_support_zero_error_existence_core_certified: Literal[True]
    explicit_periodized_gaussian_witness_certified: Literal[True]
    exact_one_peak_ray_optimum_xi_d_gt_one_certified: Literal[True]
    exact_one_peak_xi_h_gt_136_certified: Literal[True]
    kinetically_compatible_algebraic_contact_certified: Literal[True]
    reference_enstrophy_selected: Literal[True]
    first_contact_certified: Literal[False]
    contact_derivative_sign_certified: Literal[False]
    reachability_certified: Literal[False]
    nse_trajectory_constructed: Literal[False]
    global_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal[
        "EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY"
    ]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    compact_existence: CompactExistenceLedger
    gaussian_definition: GaussianDefinitionLedger
    polynomial_majorants: PolynomialMajorantLedger
    euclidean_invariants: EuclideanInvariantLedger
    image_tails: TailLedger
    xi_gate: XiLedger
    algebraic_contact: AlgebraicContactLedger
    primitive_fourier: PrimitiveFourierLedger
    truth: TruthBoundary


class B182OnePeakPeriodizedGaussianCertificate(StrictCertificateModel):
    schema_version: Literal["b182-one-peak-periodized-gaussian-ray-optimum-v1"]
    source: SourceLedger
    compact_existence: CompactExistenceLedger
    gaussian_definition: GaussianDefinitionLedger
    polynomial_majorants: PolynomialMajorantLedger
    euclidean_invariants: EuclideanInvariantLedger
    image_tails: TailLedger
    xi_gate: XiLedger
    algebraic_contact: AlgebraicContactLedger
    primitive_fourier: PrimitiveFourierLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            compact_existence=self.compact_existence,
            gaussian_definition=self.gaussian_definition,
            polynomial_majorants=self.polynomial_majorants,
            euclidean_invariants=self.euclidean_invariants,
            image_tails=self.image_tails,
            xi_gate=self.xi_gate,
            algebraic_contact=self.algebraic_contact,
            primitive_fourier=self.primitive_fourier,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B182 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B182EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b182-one-peak-periodized-gaussian-ray-optimum-summary-v1"]
    scope: Literal["one_peak_periodized_gaussian_kinetically_compatible_algebraic_contact_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    xi_d_lower: Literal["3*q_D*10^14*(99/100)^4/(101/100)^6>1"]
    xi_h_lower: Literal["3*q_H*10^14*(99/100)^4/(101/100)^6>136"]
    contact: Literal["F=0_and_H_star<E_ref_but_no_trajectory_or_first_contact"]
    primitive_mode: Literal["hat_V_lambda(1,0,0)_not_equal_0"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B182 artifact set drifted")
        return self


class B182DependencyPaths(StrictCertificateModel):
    root: Path


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = left.copy()
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction(0)) + coefficient
        if result[monomial] == 0:
            del result[monomial]
    return result


def _polynomial_scale(polynomial: Polynomial, scalar: Fraction | int) -> Polynomial:
    return {
        monomial: coefficient * scalar
        for monomial, coefficient in polynomial.items()
        if coefficient * scalar != 0
    }


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial: Monomial = (
                left_monomial[0] + right_monomial[0],
                left_monomial[1] + right_monomial[1],
                left_monomial[2] + right_monomial[2],
            )
            result[monomial] = (
                result.get(monomial, Fraction(0)) + left_coefficient * right_coefficient
            )
    return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}


def _polynomial_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        power = monomial[axis]
        if power == 0:
            continue
        differentiated = list(monomial)
        differentiated[axis] -= 1
        result[(differentiated[0], differentiated[1], differentiated[2])] = coefficient * power
    return result


def _multiply_coordinate(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        shifted = list(monomial)
        shifted[axis] += 1
        result[(shifted[0], shifted[1], shifted[2])] = coefficient
    return result


def _gaussian_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    return _polynomial_add(
        _polynomial_derivative(polynomial, axis),
        _polynomial_scale(_multiply_coordinate(polynomial, axis), -2),
    )


def _curl(field: PolynomialVector) -> PolynomialVector:
    rows: list[Polynomial] = []
    for axis in range(3):
        positive = _gaussian_derivative(field[(axis + 2) % 3], (axis + 1) % 3)
        negative = _gaussian_derivative(field[(axis + 1) % 3], (axis + 2) % 3)
        rows.append(_polynomial_add(positive, _polynomial_scale(negative, -1)))
    return (rows[0], rows[1], rows[2])


def _gradient(field: PolynomialVector) -> PolynomialMatrix:
    return (
        (
            _gaussian_derivative(field[0], 0),
            _gaussian_derivative(field[1], 0),
            _gaussian_derivative(field[2], 0),
        ),
        (
            _gaussian_derivative(field[0], 1),
            _gaussian_derivative(field[1], 1),
            _gaussian_derivative(field[2], 1),
        ),
        (
            _gaussian_derivative(field[0], 2),
            _gaussian_derivative(field[1], 2),
            _gaussian_derivative(field[2], 2),
        ),
    )


def _coefficient_l1(polynomial: Polynomial) -> int:
    value = sum(abs(coefficient) for coefficient in polynomial.values())
    if value.denominator != 1:
        raise ValueError("the B182 polynomial coefficient norm is not integral")
    return value.numerator


def _field_coefficient_l1(field: PolynomialVector | PolynomialMatrix) -> int:
    total = 0
    for row in field:
        if isinstance(row, dict):
            total += _coefficient_l1(row)
        else:
            total += sum(_coefficient_l1(polynomial) for polynomial in row)
    return total


def _polynomial_degree(polynomial: Polynomial) -> int:
    return max((sum(monomial) for monomial in polynomial), default=-1)


def _field_degree(field: PolynomialVector | PolynomialMatrix) -> int:
    degrees: list[int] = []
    for row in field:
        if isinstance(row, dict):
            degrees.append(_polynomial_degree(row))
        else:
            degrees.extend(_polynomial_degree(polynomial) for polynomial in row)
    return max(degrees)


def _odd_double_factorial(maximum: int) -> int:
    result = 1
    for value in range(1, maximum + 1, 2):
        result *= value
    return result


def _normalized_even_gaussian_moment(power: int, gaussian_rate: int) -> Fraction:
    if power % 2:
        raise ValueError("the B182 exact Gaussian moment requires an even power")
    return Fraction(
        _odd_double_factorial(power - 1),
        (2 * gaussian_rate) ** (power // 2),
    )


def _integral_ratio(polynomial: Polynomial, gaussian_rate: int) -> Fraction:
    result = Fraction(0)
    for monomial, coefficient in polynomial.items():
        if any(power % 2 for power in monomial):
            continue
        moment = Fraction(1)
        for power in monomial:
            moment *= _normalized_even_gaussian_moment(power, gaussian_rate)
        result += coefficient * moment
    return result


def _explicit_polynomial_fields() -> tuple[
    PolynomialVector,
    PolynomialVector,
    PolynomialMatrix,
    PolynomialMatrix,
]:
    potential: PolynomialVector = (
        {},
        {(3, 0, 2): Fraction(-1)},
        {(3, 3, 2): Fraction(-1)},
    )
    velocity = _curl(potential)
    vorticity = _curl(velocity)
    return velocity, vorticity, _gradient(vorticity), _gradient(velocity)


def _euclidean_invariant_ratios() -> tuple[Fraction, Fraction, Fraction, Fraction]:
    velocity, vorticity, grad_vorticity, grad_velocity = _explicit_polynomial_fields()
    kinetic_energy = sum(
        (_integral_ratio(_polynomial_multiply(component, component), 2) for component in velocity),
        start=Fraction(0),
    ) / Fraction(2)
    enstrophy = sum(
        (_integral_ratio(_polynomial_multiply(component, component), 2) for component in vorticity),
        start=Fraction(0),
    ) / Fraction(2)
    dissipation = sum(
        (
            _integral_ratio(_polynomial_multiply(component, component), 2)
            for row in grad_vorticity
            for component in row
        ),
        start=Fraction(0),
    )
    stretching = Fraction(0)
    for axis in range(3):
        for component in range(3):
            integrand = _polynomial_multiply(
                _polynomial_multiply(vorticity[axis], grad_velocity[axis][component]),
                vorticity[component],
            )
            stretching += _integral_ratio(integrand, 3)
    return kinetic_energy, enstrophy, dissipation, stretching


def _centered_polynomial_moment_upper(degree: int, gaussian_rate: int) -> Fraction:
    moment = _normalized_even_gaussian_moment(degree, gaussian_rate)
    return Fraction(2 ** (degree - 1)) * (1 + Fraction(3**degree) * moment)


def _shifted_polynomial_multiplier(degree: int, gaussian_rate: int) -> Fraction:
    centered = _centered_polynomial_moment_upper(degree, gaussian_rate)
    return Fraction(2 ** (degree - 1)) * (centered + 1)


def _exp_series_upper(rate: int) -> Fraction:
    return Fraction(factorial(EXP_SERIES_ORDER), rate**EXP_SERIES_ORDER)


def _inverse_power_sum_upper(power: int) -> Fraction:
    if power <= 1:
        raise ValueError("the B182 integral-test power must exceed one")
    return Fraction(power, power - 1)


def _quadratic_relative_tail(
    coefficient_cap: int,
    polynomial_degree: int,
    euclidean_ratio: Fraction,
    *,
    enstrophy_half: bool,
) -> Fraction:
    total_degree = 2 * polynomial_degree
    shell_power = total_degree + 2
    inverse_power = 2 * EXP_SERIES_ORDER - shell_power
    exponential_upper = _exp_series_upper(18 * CONCENTRATION**2)
    normalized_tail = (
        Fraction(26)
        * coefficient_cap**2
        * _shifted_polynomial_multiplier(total_degree, 2)
        * (12 * CONCENTRATION) ** total_degree
        * exponential_upper
        * _inverse_power_sum_upper(inverse_power)
    )
    denominator = 2 * euclidean_ratio if enstrophy_half else euclidean_ratio
    relative_tail: Fraction = normalized_tail / denominator
    return relative_tail


def _cubic_relative_tail() -> Fraction:
    total_degree = 30
    shell_power = total_degree + 6
    inverse_power = 2 * EXP_SERIES_ORDER - shell_power
    exponential_upper = _exp_series_upper(12 * CONCENTRATION**2)
    normalized_tail = (
        Fraction(729)
        * VORTICITY_COEFFICIENT_CAP**2
        * GRAD_W_COEFFICIENT_CAP
        * _shifted_polynomial_multiplier(total_degree, 3)
        * (24 * CONCENTRATION) ** total_degree
        * exponential_upper
        * _inverse_power_sum_upper(inverse_power)
    )
    relative_tail: Fraction = normalized_tail / EUCLIDEAN_STRETCHING_RATIO
    return relative_tail


def _tail_relative_bounds() -> tuple[Fraction, Fraction, Fraction, Fraction]:
    return (
        _quadratic_relative_tail(
            W_COEFFICIENT_CAP,
            9,
            EUCLIDEAN_KINETIC_RATIO,
            enstrophy_half=True,
        ),
        _quadratic_relative_tail(
            VORTICITY_COEFFICIENT_CAP,
            10,
            EUCLIDEAN_ENSTROPHY_RATIO,
            enstrophy_half=True,
        ),
        _quadratic_relative_tail(
            GRAD_VORTICITY_COEFFICIENT_CAP,
            11,
            EUCLIDEAN_DISSIPATION_RATIO,
            enstrophy_half=False,
        ),
        _cubic_relative_tail(),
    )


def _certified_xi_d_lower() -> Fraction:
    return PI_LOWER * IDEAL_XI_RATIONAL * CONCENTRATION**2 * RELATIVE_LOWER**4 / RELATIVE_UPPER**6


def _certified_xi_h_lower() -> Fraction:
    return PI_LOWER * IDEAL_XI_H_RATIONAL * CONCENTRATION**2 * RELATIVE_LOWER**4 / RELATIVE_UPPER**6


def _theta_ideal_rational() -> Fraction:
    return (
        Fraction(16, 3**6)
        * EUCLIDEAN_STRETCHING_RATIO**4
        / (EUCLIDEAN_ENSTROPHY_RATIO**3 * EUCLIDEAN_DISSIPATION_RATIO**3)
    )


def _certified_theta_bounds() -> tuple[Fraction, Fraction]:
    ideal = _theta_ideal_rational()
    lower = PI_LOWER * ideal * RELATIVE_LOWER**4 / RELATIVE_UPPER**6
    upper = PI_UPPER * ideal * RELATIVE_UPPER**4 / RELATIVE_LOWER**6
    return lower, upper


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _dependency_path(root: Path, role: DependencyRole) -> Path:
    for expected_role, relative_path, _ in EXPECTED_DEPENDENCIES:
        if expected_role == role:
            return root / relative_path
    raise ValueError(f"unknown B182 dependency role: {role}")


def _dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required sealed B182 dependency is missing: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required sealed B182 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_sha256))
    return tuple(rows)


def _execution_closure_artifacts(root: Path) -> tuple[ExecutionClosureArtifact, ...]:
    rows: list[ExecutionClosureArtifact] = []
    for role, module, relative_path, expected_sha256 in EXPECTED_EXECUTION_CLOSURE:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(
                f"required B182 execution-closure artifact is missing: {relative_path}"
            )
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required B182 execution-closure artifact drifted: {relative_path}")
        rows.append(
            ExecutionClosureArtifact(
                role=role,
                module=module,
                path=relative_path,
                sha256=observed_sha256,
            )
        )
    return tuple(rows)


def _rehash_b181_summary_artifacts(root: Path, summary: B181SummaryReplay) -> None:
    for artifact in summary.artifacts:
        path = root / artifact.path
        if not path.is_file():
            raise FileNotFoundError(f"sealed B181 summary artifact is missing: {artifact.path}")
        if sha256(path) != artifact.sha256:
            raise ValueError(f"sealed B181 summary artifact drifted: {artifact.path}")


def _strict_b181_replay(root: Path) -> None:
    certificate = B181CertificateReplay.model_validate_json(
        _dependency_path(root, "b181_certificate").read_text(), strict=True
    )
    summary = B181SummaryReplay.model_validate_json(
        _dependency_path(root, "b181_summary").read_text(), strict=True
    )
    _rehash_b181_summary_artifacts(root, summary)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("sealed B181 certificate and summary disagree")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("sealed B181 certificate and summary truth boundaries disagree")


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = _dependency_artifacts(root)
    execution_closure = _execution_closure_artifacts(root)
    _strict_b181_replay(root)
    return SourceLedger(
        sealed_b181_commit=SEALED_B181_COMMIT,
        sealed_b181_tag="breakthrough-181-kinetic-contact-exclusion",
        compact_profile_commit=COMPACT_PROFILE_COMMIT,
        critical_scaling_commit=CRITICAL_SCALING_COMMIT,
        dependencies=dependencies,
        execution_closure=execution_closure,
        every_dependency_byte_locked=True,
        b181_certificate_strictly_reparsed_with_local_models=True,
        b181_summary_strictly_reparsed_with_local_models=True,
        b181_summary_artifacts_rehashed=True,
        compact_profile_and_scaling_proofs_locked=True,
        every_executed_package_import_byte_locked=True,
        no_b181_runtime_import=True,
        b182_module_promoted_separately_from_execution_closure=True,
    )


def _compact_existence_ledger() -> CompactExistenceLedger:
    return CompactExistenceLedger(
        profile="W_in_Cc_infinity_R3_divW=0_E=e>0_S=s>0_D=d>0",
        support="supp_W_subset_ball_Rsupp",
        placement="V_lambda=lambda^(1/2)*W(lambda*(x-x0))_in_one_torus_chart",
        threshold="lambda>max(Rsupp/pi,8*e^2*d/(pi^2*s^2))",
        scaling="E=e_D=lambda^2*d_S=lambda^(3/2)*s",
        xi_formula="Xi_D=lambda^2*pi^4*s^4/(64*e^4*d^2)",
        zero_image_error=True,
        xi_strictly_greater_than_one=True,
    )


def _gaussian_definition_ledger() -> GaussianDefinitionLedger:
    return GaussianDefinitionLedger(
        l2_pairing="physical_torus_integral",
        raw_fourier_coefficients="hat_f_k=V^(-1)*integral_T3_f*exp(-ikx)",
        b181_unitary_coefficients="f_k=sqrt(V)*hat_f_k",
        euclidean_unfolding_has_hidden_volume_factor=False,
        vector_potential="A=-(0,x^3*z^2,x^3*y^3*z^2)*exp(-abs(x)^2)",
        euclidean_velocity="W=curl(A)",
        concentration=CONCENTRATION,
        periodized_potential=("A_lambda=lambda^(-1/2)*sum_m_A(lambda*(x-x0+2*pi*m))"),
        periodized_velocity="V_lambda=curl(A_lambda)",
        one_peak_meaning="one_periodized_Euclidean_packet_per_fundamental_cell",
        unique_spatial_maximum_certified=False,
        smooth_real_periodic_divergence_free_mean_zero=True,
    )


def _polynomial_majorant_ledger() -> PolynomialMajorantLedger:
    velocity, vorticity, grad_vorticity, grad_velocity = _explicit_polynomial_fields()
    actual = (
        _field_coefficient_l1(velocity),
        _field_degree(velocity),
        _field_coefficient_l1(vorticity),
        _field_degree(vorticity),
        _field_coefficient_l1(grad_vorticity),
        _field_degree(grad_vorticity),
        _field_coefficient_l1(grad_velocity),
        _field_degree(grad_velocity),
    )
    if actual != (19, 9, 146, 10, 1870, 11, 236, 10):
        raise ValueError("the B182 explicit polynomial reconstruction drifted")
    return PolynomialMajorantLedger(
        w_actual_l1=19,
        w_cap=W_COEFFICIENT_CAP,
        w_degree=9,
        vorticity_actual_l1=146,
        vorticity_cap=VORTICITY_COEFFICIENT_CAP,
        vorticity_degree=10,
        grad_vorticity_actual_l1=1870,
        grad_vorticity_cap=GRAD_VORTICITY_COEFFICIENT_CAP,
        grad_vorticity_degree=11,
        grad_w_actual_l1=236,
        grad_w_cap=GRAD_W_COEFFICIENT_CAP,
        grad_w_degree=10,
    )


def _euclidean_invariant_ledger() -> EuclideanInvariantLedger:
    kinetic_energy, enstrophy, dissipation, stretching = _euclidean_invariant_ratios()
    return EuclideanInvariantLedger(
        kinetic_energy="h0=h_ratio*(pi/2)^(3/2)",
        kinetic_energy_ratio=ExactRational.from_fraction(kinetic_energy),
        enstrophy="e0=e_ratio*(pi/2)^(3/2)",
        enstrophy_ratio=ExactRational.from_fraction(enstrophy),
        dissipation="d0=d_ratio*(pi/2)^(3/2)",
        dissipation_ratio=ExactRational.from_fraction(dissipation),
        stretching="s0=s_ratio*(pi/3)^(3/2)",
        stretching_ratio=ExactRational.from_fraction(stretching),
        stretching_positive=True,
        exact_polynomial_gaussian_calculus=True,
    )


def _tail_ledger() -> TailLedger:
    kinetic_tail, enstrophy_tail, dissipation_tail, stretching_tail = _tail_relative_bounds()
    return TailLedger(
        quadratic_unfolding=("fix_m_and_sum_h=n-m_over_Z3_with_penalty_exp(-Lambda^2*abs(h)^2/2)"),
        cubic_unfolding=(
            "fix_m_and_sum_p=n-m_q=l-m_over_Z3xZ3_with_penalty_"
            "exp(-(abs(P)^2+abs(Q)^2+abs(P-Q)^2)/3)"
        ),
        pi_bounds="3<pi<4",
        quadratic_shell_count="(2j+1)^3-(2j-1)^3=24j^2+2<=26j^2",
        cubic_shell_count="(2j+1)^6-(2j-1)^6<=729j^6",
        quadratic_penalty="exp(-18*lambda^2*j^2)",
        cubic_penalty="exp(-12*lambda^2*j^2)",
        exponential_series="exp(-T)<=40!/T^40",
        exp_series_shell_bound="j^K*exp(-T*j^2)<=40!*j^(-(80-K))/T^40",
        integral_test="sum_j>=1_j^(-p)<=1+1/(p-1)=p/(p-1)_for_p>1",
        kinetic_energy_relative_tail_upper=ExactRational.from_fraction(kinetic_tail),
        enstrophy_relative_tail_upper=ExactRational.from_fraction(enstrophy_tail),
        dissipation_relative_tail_upper=ExactRational.from_fraction(dissipation_tail),
        stretching_relative_tail_upper=ExactRational.from_fraction(stretching_tail),
        kinetic_energy_relative_tail_below_one_percent=True,
        enstrophy_relative_tail_below_one_percent=True,
        dissipation_relative_tail_below_one_percent=True,
        stretching_relative_tail_below_one_percent=True,
        kinetic_energy_two_sided=("99*lambda^(-2)*h0/100<=H_lambda<=101*lambda^(-2)*h0/100"),
        enstrophy_two_sided="99*e0/100<=e_lambda<=101*e0/100",
        dissipation_two_sided=("99*lambda^2*d0/100<=d_lambda<=101*lambda^2*d0/100"),
        stretching_two_sided=("99*lambda^(3/2)*s0/100<=s_lambda<=101*lambda^(3/2)*s0/100"),
        stretching_positive=True,
    )


def _xi_ledger() -> XiLedger:
    expected_q_d = (
        Fraction(8, 3**6)
        * EUCLIDEAN_STRETCHING_RATIO**4
        / (EUCLIDEAN_ENSTROPHY_RATIO**4 * EUCLIDEAN_DISSIPATION_RATIO**2)
    )
    expected_q_h = (
        Fraction(16, 3**6)
        * EUCLIDEAN_STRETCHING_RATIO**4
        / (EUCLIDEAN_ENSTROPHY_RATIO**2 * EUCLIDEAN_DISSIPATION_RATIO**3 * EUCLIDEAN_KINETIC_RATIO)
    )
    if expected_q_d != IDEAL_XI_RATIONAL:
        raise ValueError("the B182 ideal Xi simplification failed")
    if expected_q_h != IDEAL_XI_H_RATIONAL:
        raise ValueError("the B182 ideal Xi_H simplification failed")
    theta_lower, theta_upper = _certified_theta_bounds()
    return XiLedger(
        ray_optimum="c_theta=4*nu*D/(3*S)",
        necessary_observable="Xi_D=Theta(V)*D(V)/(2*E(V))",
        quotient="Xi_D=pi^4*S^4/(64*E^4*D^2)",
        xi_d_ideal_identity="Xi_D_ideal=lambda^2*q_D*pi",
        q_d=ExactRational.from_fraction(expected_q_d),
        xi_h_observable="Xi_H=Theta(V)*E(V)/H(V)",
        xi_h_quotient="Xi_H=pi^4*S^4/(32*E^2*D^3*H)",
        xi_h_ideal_identity="Xi_H_ideal=lambda^2*q_H*pi",
        q_h=ExactRational.from_fraction(expected_q_h),
        relative_lower=ExactRational.from_fraction(RELATIVE_LOWER),
        relative_upper=ExactRational.from_fraction(RELATIVE_UPPER),
        pi_lower=PI_LOWER,
        xi_d_certified_lower=ExactRational.from_fraction(_certified_xi_d_lower()),
        xi_d_certified_lower_strictly_greater_than_one=True,
        xi_h_certified_lower=ExactRational.from_fraction(_certified_xi_h_lower()),
        xi_h_certified_lower_strictly_greater_than_136=True,
        theta_lower=ExactRational.from_fraction(theta_lower),
        theta_upper=ExactRational.from_fraction(theta_upper),
        theta_strictly_between_1e_minus_14_and_one=True,
    )


def _algebraic_contact_ledger() -> AlgebraicContactLedger:
    q_at_100_upper = Fraction(101 * factorial(20), 100**20)
    theta_lower, _ = _certified_theta_bounds()
    if not q_at_100_upper < Fraction(1, 10**14) < theta_lower:
        raise ValueError("the B182 implicit contact-root upper bound failed")
    if not _certified_xi_h_lower() > 136 > 101:
        raise ValueError("the B182 kinetic contact-compatibility comparison failed")
    return AlgebraicContactLedger(
        ray_optimal_state="u_star=c_theta*V_lambda",
        ray_optimal_saturation="theta(u_star)=Theta(V_lambda)",
        implicit_root="(1+z_star)*exp(-z_star)=Theta_with_unique_z_star>0",
        root_upper_proof="g(100)<101*20!/100^20<1e-14<Theta_implies_z_star<100",
        root_strict_upper=100,
        reference="E_ref=E_star*exp(-z_star)",
        ratio="r_star=E_star/E_ref=exp(z_star)",
        exact_gap_identity="F/C0=Theta*r_star-(1+z_star)=0",
        kinetic_compatibility="E_ref/H_star=Xi_H/(1+z_star)>136/101>1",
        static_algebraic_contact_certified=True,
        forward_preimage_or_first_contact_certified=False,
    )


def _primitive_fourier_ledger() -> PrimitiveFourierLedger:
    if not Fraction(0) < Fraction(1, CONCENTRATION**2) < 6:
        raise ValueError("the B182 primitive Fourier coefficient gate failed")
    return PrimitiveFourierLedger(
        primitive_mode="k=(1,0,0)",
        frequency="xi=1/lambda",
        potential_component_factor="xi*(6-xi^2)*exp(-xi^2/4)",
        exact_nonzero_gate="0<lambda^(-2)<6",
        velocity_third_component_nonzero=True,
        nontrivial_isotropic_integer_replication_excluded=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        compact_support_zero_error_existence_core_certified=True,
        explicit_periodized_gaussian_witness_certified=True,
        exact_one_peak_ray_optimum_xi_d_gt_one_certified=True,
        exact_one_peak_xi_h_gt_136_certified=True,
        kinetically_compatible_algebraic_contact_certified=True,
        reference_enstrophy_selected=True,
        first_contact_certified=False,
        contact_derivative_sign_certified=False,
        reachability_certified=False,
        nse_trajectory_constructed=False,
        global_continuation_certified=False,
        blowup_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict=(
            "EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY"
        ),
    )


def build_b182_one_peak_periodized_gaussian(
    paths: B182DependencyPaths,
) -> B182OnePeakPeriodizedGaussianCertificate:
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        compact_existence=_compact_existence_ledger(),
        gaussian_definition=_gaussian_definition_ledger(),
        polynomial_majorants=_polynomial_majorant_ledger(),
        euclidean_invariants=_euclidean_invariant_ledger(),
        image_tails=_tail_ledger(),
        xi_gate=_xi_ledger(),
        algebraic_contact=_algebraic_contact_ledger(),
        primitive_fourier=_primitive_fourier_ledger(),
        truth=_truth_boundary(),
    )
    return B182OnePeakPeriodizedGaussianCertificate(
        schema_version="b182-one-peak-periodized-gaussian-ray-optimum-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b182_summary(
    root: Path,
    proof_path: Path,
    design_review_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B182EvidenceSummary:
    certificate = B182OnePeakPeriodizedGaussianCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    paths = (
        Path(__file__).resolve(),
        proof_path,
        design_review_path,
        evidence_readme_path,
        certificate_path,
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "research_design_review",
        "evidence_readme",
        "certificate",
    )
    artifact_rows = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, paths, strict=True)
    )
    artifacts = (
        artifact_rows[0],
        artifact_rows[1],
        artifact_rows[2],
        artifact_rows[3],
        artifact_rows[4],
    )
    return B182EvidenceSummary(
        schema_version="b182-one-peak-periodized-gaussian-ray-optimum-summary-v1",
        scope="one_peak_periodized_gaussian_kinetically_compatible_algebraic_contact_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        xi_d_lower="3*q_D*10^14*(99/100)^4/(101/100)^6>1",
        xi_h_lower="3*q_H*10^14*(99/100)^4/(101/100)^6>136",
        contact="F=0_and_H_star<E_ref_but_no_trajectory_or_first_contact",
        primitive_mode="hat_V_lambda(1,0,0)_not_equal_0",
        truth_boundary=certificate.truth,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("design_review", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b182_one_peak_periodized_gaussian(
            B182DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b182_summary(
        arguments.root,
        arguments.proof,
        arguments.design_review,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
