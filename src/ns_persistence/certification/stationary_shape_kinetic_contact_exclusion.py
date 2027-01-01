from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type DependencyRole = Literal[
    "b180_python_source",
    "b180_proof",
    "b180_certificate",
    "b180_summary",
]
type EvidenceRole = Literal["python_source", "proof", "evidence_readme", "certificate"]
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

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B180_COMMIT: Literal["9112e094ffdbe226560626cfa95eb9daac33f2bb"] = (
    "9112e094ffdbe226560626cfa95eb9daac33f2bb"
)
TOTAL_RADIUS = Fraction(1917, 1_000_000_000_000)
RADIUS_COARSE_UPPER = Fraction(1, 100_000_000)
ENSTROPHY_LOWER = Fraction(597, 500)
CENTER_DISSIPATION_UPPER = Fraction(1_666_467, 500_000)
THETA_COARSE_UPPER = Fraction(1, 51_200)
ROOT_DISSIPATION_CAP = Fraction(40_000_000_400_000_001, 10_000_000_000_000_000)
ROOT_DISSIPATION_COARSE_UPPER = Fraction(5)
ROOT_DISSIPATION_RATIO_COARSE_UPPER = Fraction(5, 2)
CONTACT_CHAIN_COARSE_UPPER = Fraction(1, 20_480)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b180_python_source",
        "src/ns_persistence/certification/stationary_shape_contact_obstruction.py",
        "71199ce6c9dc37541db484fdbc781f769d55f27a6b28a96090061cffedba0787",
    ),
    (
        "b180_proof",
        "proofs/b180-state-reference-contact-obstruction.md",
        "e61f683a5503bffd146a805ca01e2dc5465c4968b14b7a5c30a736a6a7066b26",
    ),
    (
        "b180_certificate",
        (
            "research/runs/b180-state-reference-contact-obstruction/"
            "b180-state-reference-contact-obstruction.json"
        ),
        "d45fcb67441ee91ee50f9e9970ff80a44e475dc79469129ef699517914942d4d",
    ),
    (
        "b180_summary",
        "research/runs/b180-state-reference-contact-obstruction/b180-summary.json",
        "e1462b994a25bc747d5edb824aebd889626a760535b5edc957706b9dbe547f0f",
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
    "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
    "proofs/b181-kinetic-contact-exclusion.md",
    "research/runs/b181-kinetic-contact-exclusion/README.md",
    "research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json",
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


class B180RootBoundReplay(StrictCertificateModel):
    torus: object
    gamma: object
    theta_shape_formula: object
    pi_upper: ExactRational
    pi_fourth_coarse_upper: object
    total_radius: ExactRational
    radius_coarse_upper: ExactRational
    cubic_constant: object
    enstrophy_lower: ExactRational
    dissipation_lower: object
    center_dissipation_upper: ExactRational
    dissipation_coarse_upper: object
    sqrt_dissipation_coarse_upper: object
    center_stretching_lower: object
    center_stretching_upper: object
    stretching_loss_formula: object
    stretching_loss_upper: object
    root_stretching_lower: object
    root_stretching_upper: object
    root_stretching_coarse_upper: object
    theta_coarse_upper: ExactRational
    stretching_minus_upper_not_used_as_root_upper: object
    theta_strictly_between_zero_and_one: object


class B180RayReplay(StrictCertificateModel):
    shape_data: object
    ray_energy: object
    ray_production: object
    amplitude: object
    ray_optimum: object
    ray_coordinate: object
    positive_production_domain: Literal["x>3/4"]
    ray_factor: object
    saturation_factorization: Literal["theta(c*w)=Theta(w)*psi(x)"]
    ray_derivative: object
    unique_positive_production_maximum: object
    maximum_value: Literal["psi(1)=1"]
    maximum_derivative: object
    maximizing_state: object
    production_at_maximum: object
    production_at_maximum_positive: Literal[True]


class B180ImplicitRootReplay(StrictCertificateModel):
    function: object
    endpoint: object
    derivative: object
    limit: object
    theta_range: object
    root_definition: Literal["(1+z_star)*exp(-z_star)=Theta(w)"]
    unique_positive_root: Literal[True]
    numerical_root_used: object
    reference_enstrophy: object
    reference_strictly_below_state: Literal["0<E_ref<E_star"]


class B180CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b180-state-reference-contact-obstruction-v1"]
    source: dict[str, object]
    root_bound: B180RootBoundReplay
    ray: B180RayReplay
    implicit_root: B180ImplicitRootReplay
    contact: dict[str, object]
    canonical_boundary: dict[str, object]
    truth: dict[str, object]
    mathematical_sha256: Sha256Digest


class B180SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b180-state-reference-contact-obstruction-summary-v1"]
    scope: Literal["exact_state_reference_contact_obstruction_only"]
    artifacts: tuple[
        SummaryArtifactReplay,
        SummaryArtifactReplay,
        SummaryArtifactReplay,
        SummaryArtifactReplay,
    ]
    mathematical_sha256: Sha256Digest
    theta_upper: Literal["Theta(w)<1/51200<1"]
    contact_sign: object
    canonical_boundary: object
    truth_boundary: dict[str, object]


class SourceLedger(StrictCertificateModel):
    sealed_b180_commit: Literal["9112e094ffdbe226560626cfa95eb9daac33f2bb"]
    sealed_b180_tag: Literal["breakthrough-180-state-reference-contact-obstruction"]
    dependencies: tuple[DependencyArtifact, ...]
    execution_closure: tuple[ExecutionClosureArtifact, ...]
    every_dependency_byte_locked: Literal[True]
    b180_certificate_strictly_reparsed_with_local_models: Literal[True]
    b180_summary_strictly_reparsed_with_local_models: Literal[True]
    b180_summary_artifacts_rehashed: Literal[True]
    every_executed_package_import_byte_locked: Literal[True]
    no_b180_runtime_import: Literal[True]
    b181_module_promoted_separately_from_execution_closure: Literal[True]

    @model_validator(mode="after")
    def exact_closures_hold(self) -> Self:
        dependencies = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if dependencies != EXPECTED_DEPENDENCIES:
            raise ValueError("the B181 dependency closure drifted")
        execution = tuple(
            (row.role, row.module, row.path, row.sha256) for row in self.execution_closure
        )
        if execution != EXPECTED_EXECUTION_CLOSURE:
            raise ValueError("the B181 execution closure drifted")
        return self


class NormalizationLedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    equation: Literal["u_t+P(u_dot_grad_u)=nu*Delta*u_unforced"]
    kinetic_energy: Literal["H=(1/2)*sum_k_abs(u_k)^2"]
    enstrophy: Literal["E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2"]
    dissipation: Literal["D=sum_k_abs(k)^4*abs(u_k)^2"]
    mean_zero: Literal[True]
    energy_identity: Literal["H_prime=-2*nu*E"]
    poincare: Literal["H<=E"]
    fourier_cauchy_schwarz: Literal["(2*E)^2<=2*H*D"]


class KineticChainLedger(StrictCertificateModel):
    candidate_time: Literal["t>=0"]
    launch_enstrophy: Literal["E0=E(0)>0"]
    energy_budget: Literal["H(t)<=H(0)<=E0"]
    ratio: Literal["r=E(t)/E0"]
    reachability_chain: Literal["r<=E/H<=D/(2*E)"]
    logarithmic_ratio: Literal["z=log(r)"]
    efficiency: Literal["Acal=L*nu*E_prime/E^2"]
    saturation: Literal["theta=nu^3*E_prime/(gamma*E^3)"]
    barrier_coefficient: Literal["C0=gamma*L*E0/nu^2"]
    barrier_coefficient_positive: Literal["C0>0"]
    gap: Literal["F=Acal-C0*(1+z)"]
    normalized_gap: Literal["F/C0=theta*r-(1+z)"]
    positive_production_deduction: Literal[
        "z>=0_and_F>=0_imply_Acal>=C0>0_hence_E_prime>0_and_theta>0"
    ]
    nonnegative_gap_chain: Literal["z>=0_and_F>=0_imply_1+z<=theta*r<=theta*E/H<=theta*D/(2*E)"]
    first_crossing_assumption_used: Literal[False]
    any_nonnegative_gap_excluded: Literal[True]


class RootShapeBoundLedger(StrictCertificateModel):
    b180_center_dissipation_upper: ExactRational
    center_norm_strict_upper: Literal[2]
    b180_total_radius: ExactRational
    radius_coarse_upper: ExactRational
    root_norm_bound: Literal["sqrt(D(w))<2+1e-8"]
    root_dissipation_cap: ExactRational
    root_dissipation_coarse_upper: ExactRational
    b180_enstrophy_lower: ExactRational
    root_enstrophy_coarse_lower: Literal[1]
    root_dissipation_ratio_coarse_upper: ExactRational
    no_square_root_rounding_used: Literal[True]

    @model_validator(mode="after")
    def exact_bounds_hold(self) -> Self:
        observed = (
            self.b180_center_dissipation_upper.as_fraction(),
            self.b180_total_radius.as_fraction(),
            self.radius_coarse_upper.as_fraction(),
            self.root_dissipation_cap.as_fraction(),
            self.root_dissipation_coarse_upper.as_fraction(),
            self.b180_enstrophy_lower.as_fraction(),
            self.root_dissipation_ratio_coarse_upper.as_fraction(),
        )
        expected = (
            CENTER_DISSIPATION_UPPER,
            TOTAL_RADIUS,
            RADIUS_COARSE_UPPER,
            ROOT_DISSIPATION_CAP,
            ROOT_DISSIPATION_COARSE_UPPER,
            ENSTROPHY_LOWER,
            ROOT_DISSIPATION_RATIO_COARSE_UPPER,
        )
        if observed != expected:
            raise ValueError("the B181 exact root-shape inputs drifted")
        if not CENTER_DISSIPATION_UPPER < 4:
            raise ValueError("the center norm bound failed")
        if not TOTAL_RADIUS < RADIUS_COARSE_UPPER:
            raise ValueError("the root radius comparison failed")
        if ROOT_DISSIPATION_CAP != (Fraction(2) + RADIUS_COARSE_UPPER) ** 2:
            raise ValueError("the root dissipation cap was not reconstructed")
        if not ROOT_DISSIPATION_CAP < ROOT_DISSIPATION_COARSE_UPPER:
            raise ValueError("the coarse root dissipation bound failed")
        if not ENSTROPHY_LOWER > 1:
            raise ValueError("the root enstrophy lower bound failed")
        if ROOT_DISSIPATION_RATIO_COARSE_UPPER != ROOT_DISSIPATION_COARSE_UPPER / 2:
            raise ValueError("the root dissipation ratio bound failed")
        return self


class RayOrbitExclusionLedger(StrictCertificateModel):
    orbit: Literal["u=c*tau_y*w_with_c>0_and_y_in_T3"]
    viscosity: Literal["nu>0_arbitrary"]
    all_positive_amplitudes: Literal["x=c/c_theta>0"]
    nonpositive_production_domain: Literal["0<x<=3/4"]
    nonpositive_production_exclusion: Literal[
        "theta<=0_and_r>0_and_z>=0_imply_F/C0=theta*r-(1+z)<0"
    ]
    positive_production_domain: Literal["x=c/c_theta>3/4"]
    ray_saturation: Literal["theta(c*tau_y*w)=Theta(w)*psi(x)"]
    translation_amplitude_invariance: Literal["D(c*tau_y*w)/(2*E(c*tau_y*w))=D(w)/(2*e(w))"]
    theta_upper: ExactRational
    dissipation_ratio_upper: ExactRational
    contact_chain_upper: ExactRational
    strict_contradiction: Literal["1+z<=theta*D/(2*E)<1/20480<1"]
    direct_threshold_contradiction: Literal["theta>2/5_but_theta<1/51200"]
    conclusion: Literal["z>=0_implies_F<0_on_the_entire_positive_amplitude_translation_orbit"]

    @model_validator(mode="after")
    def exact_exclusion_holds(self) -> Self:
        if self.theta_upper.as_fraction() != THETA_COARSE_UPPER:
            raise ValueError("the B181 theta bound drifted")
        if self.dissipation_ratio_upper.as_fraction() != ROOT_DISSIPATION_RATIO_COARSE_UPPER:
            raise ValueError("the B181 dissipation ratio bound drifted")
        if self.contact_chain_upper.as_fraction() != CONTACT_CHAIN_COARSE_UPPER:
            raise ValueError("the B181 contact-chain bound drifted")
        if THETA_COARSE_UPPER * ROOT_DISSIPATION_RATIO_COARSE_UPPER != (CONTACT_CHAIN_COARSE_UPPER):
            raise ValueError("the B181 contact-chain arithmetic failed")
        if not CONTACT_CHAIN_COARSE_UPPER < 1:
            raise ValueError("the B181 strict contradiction failed")
        return self


class B180PairExclusionLedger(StrictCertificateModel):
    implicit_root: Literal["(1+z_star)*exp(-z_star)=Theta(w)_with_z_star>0"]
    required_ratio: Literal["r=exp(z_star)=(1+z_star)/Theta(w)"]
    required_ratio_lower: Literal["r>1/Theta(w)>51200"]
    kinetic_ratio_upper: Literal["r<D(w)/(2*e(w))<5/2"]
    conclusion: Literal[
        "no_smooth_periodic_NSE_trajectory_with_E0=E_ref_reaches_a_translation_of_u_star"
    ]
    forward_preimage_excluded_for_b180_pair: Literal[True]


class TruthBoundary(StrictCertificateModel):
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


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    normalization: NormalizationLedger
    kinetic_chain: KineticChainLedger
    root_shape_bound: RootShapeBoundLedger
    ray_orbit_exclusion: RayOrbitExclusionLedger
    b180_pair_exclusion: B180PairExclusionLedger
    truth: TruthBoundary


class B181KineticContactExclusionCertificate(StrictCertificateModel):
    schema_version: Literal["b181-kinetic-contact-exclusion-v1"]
    source: SourceLedger
    normalization: NormalizationLedger
    kinetic_chain: KineticChainLedger
    root_shape_bound: RootShapeBoundLedger
    ray_orbit_exclusion: RayOrbitExclusionLedger
    b180_pair_exclusion: B180PairExclusionLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            normalization=self.normalization,
            kinetic_chain=self.kinetic_chain,
            root_shape_bound=self.root_shape_bound,
            ray_orbit_exclusion=self.ray_orbit_exclusion,
            b180_pair_exclusion=self.b180_pair_exclusion,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B181 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B181EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b181-kinetic-contact-exclusion-summary-v1"]
    scope: Literal["b175_positive_amplitude_translation_orbit_only"]
    artifacts: tuple[EvidenceArtifact, EvidenceArtifact, EvidenceArtifact, EvidenceArtifact]
    mathematical_sha256: Sha256Digest
    orbit_contact_exclusion: Literal["z>=0_implies_F<0"]
    b180_pair_preimage_exclusion: Literal["required_r>51200_but_reachable_r<5/2"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B181 artifact set drifted")
        return self


class B181DependencyPaths(StrictCertificateModel):
    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _dependency_path(root: Path, role: DependencyRole) -> Path:
    for expected_role, relative_path, _ in EXPECTED_DEPENDENCIES:
        if expected_role == role:
            return root / relative_path
    raise ValueError(f"unknown B181 dependency role: {role}")


def _dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required sealed B181 dependency is missing: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required sealed B181 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_sha256))
    return tuple(rows)


def _execution_closure_artifacts(root: Path) -> tuple[ExecutionClosureArtifact, ...]:
    rows: list[ExecutionClosureArtifact] = []
    for role, module, relative_path, expected_sha256 in EXPECTED_EXECUTION_CLOSURE:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(
                f"required B181 execution-closure artifact is missing: {relative_path}"
            )
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required B181 execution-closure artifact drifted: {relative_path}")
        rows.append(
            ExecutionClosureArtifact(
                role=role,
                module=module,
                path=relative_path,
                sha256=observed_sha256,
            )
        )
    return tuple(rows)


def _rehash_b180_summary_artifacts(root: Path, summary: B180SummaryReplay) -> None:
    for artifact in summary.artifacts:
        path = root / artifact.path
        if not path.is_file():
            raise FileNotFoundError(f"sealed B180 summary artifact is missing: {artifact.path}")
        if sha256(path) != artifact.sha256:
            raise ValueError(f"sealed B180 summary artifact drifted: {artifact.path}")


def _strict_b180_replay(root: Path) -> None:
    certificate = B180CertificateReplay.model_validate_json(
        _dependency_path(root, "b180_certificate").read_text(), strict=True
    )
    summary = B180SummaryReplay.model_validate_json(
        _dependency_path(root, "b180_summary").read_text(), strict=True
    )
    _rehash_b180_summary_artifacts(root, summary)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("sealed B180 certificate and summary disagree")
    bound = certificate.root_bound
    if bound.total_radius.as_fraction() != TOTAL_RADIUS:
        raise ValueError("sealed B180 root radius drifted")
    if bound.radius_coarse_upper.as_fraction() != RADIUS_COARSE_UPPER:
        raise ValueError("sealed B180 coarse radius drifted")
    if bound.enstrophy_lower.as_fraction() != ENSTROPHY_LOWER:
        raise ValueError("sealed B180 enstrophy lower bound drifted")
    if bound.center_dissipation_upper.as_fraction() != CENTER_DISSIPATION_UPPER:
        raise ValueError("sealed B180 center dissipation bound drifted")
    if bound.theta_coarse_upper.as_fraction() != THETA_COARSE_UPPER:
        raise ValueError("sealed B180 theta bound drifted")


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = _dependency_artifacts(root)
    execution_closure = _execution_closure_artifacts(root)
    _strict_b180_replay(root)
    return SourceLedger(
        sealed_b180_commit=SEALED_B180_COMMIT,
        sealed_b180_tag="breakthrough-180-state-reference-contact-obstruction",
        dependencies=dependencies,
        execution_closure=execution_closure,
        every_dependency_byte_locked=True,
        b180_certificate_strictly_reparsed_with_local_models=True,
        b180_summary_strictly_reparsed_with_local_models=True,
        b180_summary_artifacts_rehashed=True,
        every_executed_package_import_byte_locked=True,
        no_b180_runtime_import=True,
        b181_module_promoted_separately_from_execution_closure=True,
    )


def _normalization_ledger() -> NormalizationLedger:
    return NormalizationLedger(
        torus="T3=(R/(2*pi*Z))^3",
        equation="u_t+P(u_dot_grad_u)=nu*Delta*u_unforced",
        kinetic_energy="H=(1/2)*sum_k_abs(u_k)^2",
        enstrophy="E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2",
        dissipation="D=sum_k_abs(k)^4*abs(u_k)^2",
        mean_zero=True,
        energy_identity="H_prime=-2*nu*E",
        poincare="H<=E",
        fourier_cauchy_schwarz="(2*E)^2<=2*H*D",
    )


def _kinetic_chain_ledger() -> KineticChainLedger:
    return KineticChainLedger(
        candidate_time="t>=0",
        launch_enstrophy="E0=E(0)>0",
        energy_budget="H(t)<=H(0)<=E0",
        ratio="r=E(t)/E0",
        reachability_chain="r<=E/H<=D/(2*E)",
        logarithmic_ratio="z=log(r)",
        efficiency="Acal=L*nu*E_prime/E^2",
        saturation="theta=nu^3*E_prime/(gamma*E^3)",
        barrier_coefficient="C0=gamma*L*E0/nu^2",
        barrier_coefficient_positive="C0>0",
        gap="F=Acal-C0*(1+z)",
        normalized_gap="F/C0=theta*r-(1+z)",
        positive_production_deduction=(
            "z>=0_and_F>=0_imply_Acal>=C0>0_hence_E_prime>0_and_theta>0"
        ),
        nonnegative_gap_chain=("z>=0_and_F>=0_imply_1+z<=theta*r<=theta*E/H<=theta*D/(2*E)"),
        first_crossing_assumption_used=False,
        any_nonnegative_gap_excluded=True,
    )


def _root_shape_bound_ledger() -> RootShapeBoundLedger:
    return RootShapeBoundLedger(
        b180_center_dissipation_upper=ExactRational.from_fraction(CENTER_DISSIPATION_UPPER),
        center_norm_strict_upper=2,
        b180_total_radius=ExactRational.from_fraction(TOTAL_RADIUS),
        radius_coarse_upper=ExactRational.from_fraction(RADIUS_COARSE_UPPER),
        root_norm_bound="sqrt(D(w))<2+1e-8",
        root_dissipation_cap=ExactRational.from_fraction(ROOT_DISSIPATION_CAP),
        root_dissipation_coarse_upper=ExactRational.from_fraction(ROOT_DISSIPATION_COARSE_UPPER),
        b180_enstrophy_lower=ExactRational.from_fraction(ENSTROPHY_LOWER),
        root_enstrophy_coarse_lower=1,
        root_dissipation_ratio_coarse_upper=ExactRational.from_fraction(
            ROOT_DISSIPATION_RATIO_COARSE_UPPER
        ),
        no_square_root_rounding_used=True,
    )


def _ray_orbit_exclusion_ledger() -> RayOrbitExclusionLedger:
    return RayOrbitExclusionLedger(
        orbit="u=c*tau_y*w_with_c>0_and_y_in_T3",
        viscosity="nu>0_arbitrary",
        all_positive_amplitudes="x=c/c_theta>0",
        nonpositive_production_domain="0<x<=3/4",
        nonpositive_production_exclusion=("theta<=0_and_r>0_and_z>=0_imply_F/C0=theta*r-(1+z)<0"),
        positive_production_domain="x=c/c_theta>3/4",
        ray_saturation="theta(c*tau_y*w)=Theta(w)*psi(x)",
        translation_amplitude_invariance=("D(c*tau_y*w)/(2*E(c*tau_y*w))=D(w)/(2*e(w))"),
        theta_upper=ExactRational.from_fraction(THETA_COARSE_UPPER),
        dissipation_ratio_upper=ExactRational.from_fraction(ROOT_DISSIPATION_RATIO_COARSE_UPPER),
        contact_chain_upper=ExactRational.from_fraction(CONTACT_CHAIN_COARSE_UPPER),
        strict_contradiction="1+z<=theta*D/(2*E)<1/20480<1",
        direct_threshold_contradiction="theta>2/5_but_theta<1/51200",
        conclusion="z>=0_implies_F<0_on_the_entire_positive_amplitude_translation_orbit",
    )


def _b180_pair_exclusion_ledger() -> B180PairExclusionLedger:
    return B180PairExclusionLedger(
        implicit_root="(1+z_star)*exp(-z_star)=Theta(w)_with_z_star>0",
        required_ratio="r=exp(z_star)=(1+z_star)/Theta(w)",
        required_ratio_lower="r>1/Theta(w)>51200",
        kinetic_ratio_upper="r<D(w)/(2*e(w))<5/2",
        conclusion=(
            "no_smooth_periodic_NSE_trajectory_with_E0=E_ref_reaches_a_translation_of_u_star"
        ),
        forward_preimage_excluded_for_b180_pair=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_kinetic_budget_chain_certified=True,
        exact_positive_amplitude_translation_orbit_exclusion_certified=True,
        b180_pair_forward_preimage_excluded=True,
        first_crossing_needed=False,
        nonnegative_gap_excluded_on_entire_certified_orbit_only=True,
        zero_or_negative_production_orbit_points_addressed=True,
        all_shapes_or_all_states_excluded=False,
        reachability_elsewhere_certified_or_refuted=False,
        no_additional_cubic_estimate_used_in_b181_contact_chain=True,
        global_continuation_certified=False,
        blowup_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict=(
            "EXACT_KINETIC_BUDGET_EXCLUSION_OF_CANONICAL_CONTACTS_ON_THE_"
            "B175_POSITIVE_AMPLITUDE_TRANSLATION_ORBIT_ONLY"
        ),
    )


def build_b181_kinetic_contact_exclusion(
    paths: B181DependencyPaths,
) -> B181KineticContactExclusionCertificate:
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        normalization=_normalization_ledger(),
        kinetic_chain=_kinetic_chain_ledger(),
        root_shape_bound=_root_shape_bound_ledger(),
        ray_orbit_exclusion=_ray_orbit_exclusion_ledger(),
        b180_pair_exclusion=_b180_pair_exclusion_ledger(),
        truth=_truth_boundary(),
    )
    return B181KineticContactExclusionCertificate(
        schema_version="b181-kinetic-contact-exclusion-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b181_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B181EvidenceSummary:
    certificate = B181KineticContactExclusionCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    paths = (Path(__file__).resolve(), proof_path, evidence_readme_path, certificate_path)
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "evidence_readme",
        "certificate",
    )
    artifact_rows = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, paths, strict=True)
    )
    artifacts = (artifact_rows[0], artifact_rows[1], artifact_rows[2], artifact_rows[3])
    return B181EvidenceSummary(
        schema_version="b181-kinetic-contact-exclusion-summary-v1",
        scope="b175_positive_amplitude_translation_orbit_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        orbit_contact_exclusion="z>=0_implies_F<0",
        b180_pair_preimage_exclusion="required_r>51200_but_reachable_r<5/2",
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
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=arguments.root))
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b181_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
