from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type DependencyRole = Literal[
    "b168_python_source",
    "b168_proof",
    "b168_certificate",
    "b168_summary",
    "b170_python_source",
    "b170_proof",
    "b170_certificate",
    "b170_summary",
    "b175_python_source",
    "b175_proof",
    "b175_certificate",
    "b175_summary",
    "b179_python_source",
    "b179_proof",
    "b179_certificate",
    "b179_summary",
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

SEALED_B168_COMMIT: Literal["d2fcdba592fc63b873ce6a08ca4df56663a24982"] = (
    "d2fcdba592fc63b873ce6a08ca4df56663a24982"
)
SEALED_B170_COMMIT: Literal["bcd080a6cda03834666db65e8d751ce2d9f43a41"] = (
    "bcd080a6cda03834666db65e8d751ce2d9f43a41"
)
SEALED_B175_COMMIT: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"] = (
    "657983bcaf029b6f60d7ec0c91be2832775b5388"
)
SEALED_B179_COMMIT: Literal["6120f2df7a8a4f655a5355514f4514b79808ba12"] = (
    "6120f2df7a8a4f655a5355514f4514b79808ba12"
)

PI_UPPER = Fraction(355, 113)
PI_FOURTH_COARSE_UPPER: Literal[100] = 100
TOTAL_RADIUS = Fraction(1917, 1_000_000_000_000)
RADIUS_COARSE_UPPER = Fraction(1, 100_000_000)
CUBIC_CONSTANT = Fraction(143, 500)
ENSTROPHY_LOWER = Fraction(597, 500)
DISSIPATION_LOWER = Fraction(833, 250)
CENTER_DISSIPATION_UPPER = Fraction(1_666_467, 500_000)
DISSIPATION_COARSE_UPPER: Literal[4] = 4
SQRT_DISSIPATION_COARSE_UPPER: Literal[2] = 2
CENTER_STRETCHING_LOWER = Fraction(10_709, 250_000)
CENTER_STRETCHING_UPPER = Fraction(42_837, 1_000_000)
ROOT_STRETCHING_LOWER = Fraction(8567, 200_000)
STRETCHING_LOSS_COARSE_UPPER = CUBIC_CONSTANT * (
    3 * DISSIPATION_COARSE_UPPER * TOTAL_RADIUS
    + 3 * SQRT_DISSIPATION_COARSE_UPPER * TOTAL_RADIUS**2
    + TOTAL_RADIUS**3
)
ROOT_STRETCHING_UPPER = CENTER_STRETCHING_UPPER + STRETCHING_LOSS_COARSE_UPPER
ROOT_STRETCHING_COARSE_UPPER = Fraction(1, 20)
THETA_COARSE_UPPER = Fraction(PI_FOURTH_COARSE_UPPER) * ROOT_STRETCHING_COARSE_UPPER**4 / 32

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b168_python_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "b168_proof",
        "research/b168-directed-tail-multiplier.md",
        "c8d926ca48d6a0e05a0772a0103103e725cd6d994b602e3c171855379d368868",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b170_python_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_proof",
        "proofs/b170-canonical-center-bridge.md",
        "47eeb8c548261a40c8492a4bd846f5b67edb37df43ee7b60e90382e6887e6880",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b175_python_source",
        "src/ns_persistence/certification/stationary_shape_root.py",
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30",
    ),
    (
        "b175_proof",
        "proofs/b175-exact-stationary-shape-root.md",
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953",
    ),
    (
        "b175_certificate",
        "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "b175_summary",
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
    (
        "b179_python_source",
        "src/ns_persistence/certification/stationary_shape_nse_curvature.py",
        "148adc9722c6076a0d30a2e9f545910895ab867b33daf8ff32b27cdc5bc9ba75",
    ),
    (
        "b179_proof",
        "proofs/b179-initial-nse-curvature.md",
        "7d7f22e492a491540dc1be3368e4fab6a8bd59d091a24e80ef6b5f46164fd163",
    ),
    (
        "b179_certificate",
        "research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json",
        "2c609c7f09276a85ca495ed4de17a62a3287c7d78d75c7b0837babfd8824cb5f",
    ),
    (
        "b179_summary",
        "research/runs/b179-initial-nse-curvature/b179-summary.json",
        "8db13596ac22c73d06bd2dd66d72742eca0175de4fd93f729416d4197c35e74f",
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
    "src/ns_persistence/certification/stationary_shape_contact_obstruction.py",
    "proofs/b180-state-reference-contact-obstruction.md",
    "research/runs/b180-state-reference-contact-obstruction/README.md",
    (
        "research/runs/b180-state-reference-contact-obstruction/"
        "b180-state-reference-contact-obstruction.json"
    ),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
        validate_default=True,
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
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


class SummaryArtifact(StrictCertificateModel):
    path: ArtifactPath
    sha256: Sha256Digest


class DependencySummaryArtifact(StrictCertificateModel):
    role: str
    path: ArtifactPath
    sha256: Sha256Digest


class B168InterpolationReplay(StrictCertificateModel):
    nearest_grid_distance_formula: Literal["sqrt(3)*pi/24"]
    gradient_lipschitz_factor: Literal[3]
    sqrt_three_upper_numerator: Literal[1733]
    sqrt_three_upper_denominator: Literal[1000]
    pi_upper_numerator: Literal[355]
    pi_upper_denominator: Literal[113]
    sqrt_three_pi_upper_numerator: Literal[123043]
    sqrt_three_pi_upper_denominator: Literal[22600]
    allowance_numerator: Literal[23501213]
    allowance_denominator: Literal[45200000]
    exact_interpolation_bound_proved: Literal[True]


class B168CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b168-directed-tail-multiplier-v1"]
    scope: Literal["exact_fixed_rho12_n24_multiplier_certificate_only"]
    dimensions: dict[str, object]
    coefficient_enclosure: dict[str, object]
    root_table: dict[str, object]
    direct_grid_scan: dict[str, object]
    second_derivative_majorant: dict[str, object]
    interpolation: B168InterpolationReplay
    multiplier: dict[str, object]
    truth_boundary: dict[str, object]


class B168SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b168-directed-tail-summary-v1"]
    scope: Literal["partial_exact_multiplier_component_only"]
    artifacts: tuple[SummaryArtifact, ...]
    multiplier_upper: Literal["47638013/45200000"]
    strict_target: Literal["53803/50000"]
    proof_boundary: dict[str, object]


class B170SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b170-canonical-center-summary-v1"]
    scope: Literal["exact_algebraic_center_bridge_only"]
    artifacts: tuple[SummaryArtifact, ...]
    mathematical_sha256: Sha256Digest
    strict_targets: dict[str, object]
    truth_boundary: dict[str, object]


class RationalIntervalReplay(StrictCertificateModel):
    lower: ExactRational
    upper: ExactRational


class B170QuadraticReplay(StrictCertificateModel):
    q12_squared: dict[str, object]
    q32_squared: dict[str, object]
    enstrophy_raw: dict[str, object]
    inside_x_squared_raw: dict[str, object]
    outside_x_squared_raw: dict[str, object]
    rational_ledger_sha256: Sha256Digest
    enstrophy: dict[str, object]
    dissipation: dict[str, object]
    enstrophy_gate: dict[str, object]
    dissipation_gate: RationalIntervalReplay
    enstrophy_gate_proved: bool
    dissipation_gate_proved: bool


class B170StretchingReplay(StrictCertificateModel):
    formula: str
    scan: dict[str, object]
    volume: dict[str, object]
    stretching: dict[str, object]
    target: RationalIntervalReplay
    target_proved: bool


class B170CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b170-canonical-center-bridge-v1"]
    source: dict[str, object]
    quadratic: B170QuadraticReplay
    distance: dict[str, object]
    stretching: B170StretchingReplay
    transfer: dict[str, object]
    ward: dict[str, object]
    truth: dict[str, object]
    mathematical_sha256: Sha256Digest


class B175D3Replay(StrictCertificateModel):
    center_distance: object
    cubic_constant: ExactRational
    denominator_floors_proved: object
    dissipation_floor: ExactRational
    dissipation_minus: object
    enstrophy_floor: ExactRational
    enstrophy_minus: object
    hessian_lipschitz_statement: object
    k3: object
    k3_target: object
    k3_target_proved: object
    operator_statement: object
    radius_identity: object
    root_radius: object
    stable_stretching_loss: object
    stretching_floor: ExactRational
    stretching_minus: object
    third_derivative_formula: object
    total_radius: ExactRational


class B175StationarityReplay(StrictCertificateModel):
    amplitude_euler_identity: object
    annihilator_identity: object
    b_prime_lambda_e_star_norm: object
    b_prime_lambda_x_star_norm: object
    b_surjective_from_x_star_orthonormal_rows: object
    fixed_rows_are_unit_modes: object
    full_stationary_equation: Literal["DlogTheta(w)=0_in_X*"]
    lambda_h2_bound: object
    multiplier_eliminated: object
    multiplier_representation: object
    noncircular_bootstrap: object
    proof_order: object
    restricted_root_equation: object
    translation_differentiability: object
    translation_ward_identities: object
    ward_identity_used_in_lambda_bound: object
    ward_multiplier_equation: object


class B175CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b175-exact-stationary-shape-root-v1"]
    source: dict[str, object]
    spaces: dict[str, object]
    residual: dict[str, object]
    ward: dict[str, object]
    schur: dict[str, object]
    radii: dict[str, object]
    d3: B175D3Replay
    transfer: dict[str, object]
    stationarity: B175StationarityReplay
    truth: dict[str, object]
    mathematical_sha256: Sha256Digest


class B175SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b175-exact-stationary-shape-root-summary-v1"]
    scope: Literal["one_full_stationary_shape_and_fixed_slice_local_coercivity"]
    artifacts: tuple[DependencySummaryArtifact, ...]
    mathematical_sha256: Sha256Digest
    root_radius: object
    extended_radius: object
    center_coercivity: object
    truth_boundary: dict[str, object]


class B179SmoothBootstrapReplay(StrictCertificateModel):
    algebra_input: object
    starting_regularity: object
    integer_index: object
    elliptic_inverse: object
    lower_order_term: object
    three_term_regularities: object
    factor_regularities: object
    projection_order: object
    gain: object
    induction: object
    every_finite_sobolev_order_certified: object
    spatial_c_infinity_certified: Literal[True]
    analyticity_certified: object


class B179TruthReplay(StrictCertificateModel):
    b169_to_all_finite_sobolev_bootstrap_certified: object
    b175_full_stationary_shape_used: object
    blowup_certified: object
    clay_problem_solved: object
    exact_initial_nse_curvature_certified: object
    explicit_short_time_horizon_certified: object
    global_continuation_certified: object
    global_trajectory_control_certified: object
    local_projected_nse_solution_only: Literal[True]
    nonquantitative_short_time_drop_certified: object
    nse_regularity_certified: object
    stationary_shape_analyticity_certified: object
    stationary_shape_spatially_smooth: object
    verdict: object


class B179CertificateReplay(StrictCertificateModel):
    schema_version: Literal["b179-initial-nse-curvature-v1"]
    source: dict[str, object]
    first_variation: dict[str, object]
    nse_dynamics: dict[str, object]
    smooth_bootstrap: B179SmoothBootstrapReplay
    curvature: dict[str, object]
    local_drop: dict[str, object]
    truth: B179TruthReplay
    mathematical_sha256: Sha256Digest


class B179SummaryReplay(StrictCertificateModel):
    schema_version: Literal["b179-initial-nse-curvature-summary-v1"]
    scope: Literal["smooth_stationary_shape_and_initial_local_NSE_curvature_only"]
    artifacts: tuple[DependencySummaryArtifact, ...]
    mathematical_sha256: Sha256Digest
    curvature_upper: object
    elliptic_bootstrap: object
    safe_local_drop: object
    truth_boundary: dict[str, object]


class SourceLedger(StrictCertificateModel):
    sealed_b168_commit: Literal["d2fcdba592fc63b873ce6a08ca4df56663a24982"]
    sealed_b170_commit: Literal["bcd080a6cda03834666db65e8d751ce2d9f43a41"]
    sealed_b175_commit: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"]
    sealed_b179_commit: Literal["6120f2df7a8a4f655a5355514f4514b79808ba12"]
    dependencies: tuple[DependencyArtifact, ...]
    execution_closure: tuple[ExecutionClosureArtifact, ...]
    every_dependency_byte_locked: Literal[True]
    dependency_certificates_strictly_reparsed: Literal[True]
    dependency_summaries_strictly_reparsed: Literal[True]
    dependency_summary_artifacts_rehashed: Literal[True]
    dependency_replay_uses_local_models_only: Literal[True]
    every_executed_package_import_byte_locked: Literal[True]
    b180_module_locked_as_promoted_python_source: Literal[True]
    root_bounds_reconstructed_from_dependencies: Literal[True]

    @model_validator(mode="after")
    def exact_dependency_closure_holds(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the B180 dependency closure drifted")
        execution_observed = tuple(
            (row.role, row.module, row.path, row.sha256) for row in self.execution_closure
        )
        if execution_observed != EXPECTED_EXECUTION_CLOSURE:
            raise ValueError("the B180 execution closure drifted")
        return self


class RootBoundLedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    gamma: Literal["gamma=27/(8*pi^4)"]
    theta_shape_formula: Literal["Theta(w)=pi^4*S(w)^4/(32*e(w)^3*D(w)^3)"]
    pi_upper: ExactRational
    pi_fourth_coarse_upper: Literal[100]
    total_radius: ExactRational
    radius_coarse_upper: ExactRational
    cubic_constant: ExactRational
    enstrophy_lower: ExactRational
    dissipation_lower: ExactRational
    center_dissipation_upper: ExactRational
    dissipation_coarse_upper: Literal[4]
    sqrt_dissipation_coarse_upper: Literal[2]
    center_stretching_lower: ExactRational
    center_stretching_upper: ExactRational
    stretching_loss_formula: Literal["Ccub*(3*4*R+3*2*R^2+R^3)"]
    stretching_loss_upper: ExactRational
    root_stretching_lower: ExactRational
    root_stretching_upper: ExactRational
    root_stretching_coarse_upper: ExactRational
    theta_coarse_upper: ExactRational
    stretching_minus_upper_not_used_as_root_upper: Literal[True]
    theta_strictly_between_zero_and_one: Literal[True]

    @model_validator(mode="after")
    def reconstructs_strict_theta_bound(self) -> Self:
        exact_values = (
            self.pi_upper.as_fraction(),
            self.total_radius.as_fraction(),
            self.radius_coarse_upper.as_fraction(),
            self.cubic_constant.as_fraction(),
            self.enstrophy_lower.as_fraction(),
            self.dissipation_lower.as_fraction(),
            self.center_dissipation_upper.as_fraction(),
            self.center_stretching_lower.as_fraction(),
            self.center_stretching_upper.as_fraction(),
            self.root_stretching_lower.as_fraction(),
            self.root_stretching_coarse_upper.as_fraction(),
        )
        expected_values = (
            PI_UPPER,
            TOTAL_RADIUS,
            RADIUS_COARSE_UPPER,
            CUBIC_CONSTANT,
            ENSTROPHY_LOWER,
            DISSIPATION_LOWER,
            CENTER_DISSIPATION_UPPER,
            CENTER_STRETCHING_LOWER,
            CENTER_STRETCHING_UPPER,
            ROOT_STRETCHING_LOWER,
            ROOT_STRETCHING_COARSE_UPPER,
        )
        if exact_values != expected_values:
            raise ValueError("the B180 exact root-bound inputs drifted")
        if not PI_UPPER < Fraction(22, 7) or not PI_UPPER**4 < PI_FOURTH_COARSE_UPPER:
            raise ValueError("the B180 pi fourth-power bound failed")
        if not TOTAL_RADIUS < RADIUS_COARSE_UPPER:
            raise ValueError("the B180 root radius coarse comparison failed")
        if not CENTER_DISSIPATION_UPPER < DISSIPATION_COARSE_UPPER:
            raise ValueError("the B180 center dissipation comparison failed")
        if DISSIPATION_COARSE_UPPER != SQRT_DISSIPATION_COARSE_UPPER**2:
            raise ValueError("the B180 square-root dissipation comparison failed")
        if self.stretching_loss_upper.as_fraction() != STRETCHING_LOSS_COARSE_UPPER:
            raise ValueError("the B180 stretching-loss reconstruction drifted")
        if self.root_stretching_upper.as_fraction() != ROOT_STRETCHING_UPPER:
            raise ValueError("the B180 root stretching upper bound drifted")
        if not ROOT_STRETCHING_UPPER < ROOT_STRETCHING_COARSE_UPPER:
            raise ValueError("the B180 coarse root stretching bound failed")
        if not ENSTROPHY_LOWER > 1 or not DISSIPATION_LOWER > 1:
            raise ValueError("the B180 denominator lower bounds failed")
        expected_theta_upper = (
            Fraction(PI_FOURTH_COARSE_UPPER) * ROOT_STRETCHING_COARSE_UPPER**4 / 32
        )
        if expected_theta_upper != THETA_COARSE_UPPER:
            raise ValueError("the B180 theta target arithmetic failed")
        if self.theta_coarse_upper.as_fraction() != expected_theta_upper:
            raise ValueError("the B180 theta upper bound drifted")
        if not 0 < ROOT_STRETCHING_LOWER < ROOT_STRETCHING_UPPER:
            raise ValueError("the B180 stretching positivity failed")
        if not 0 < THETA_COARSE_UPPER < 1:
            raise ValueError("the B180 strict theta comparison failed")
        return self


class RayLedger(StrictCertificateModel):
    shape_data: Literal["e=E(w)>0_S=S(w)>0_D=(w,Lambda*w)E>0"]
    ray_energy: Literal["E(c*w)=e*c^2"]
    ray_production: Literal["R(c*w)=S*c^3-nu*D*c^2"]
    amplitude: Literal["c>0"]
    ray_optimum: Literal["c_theta=4*nu*D/(3*S)"]
    ray_coordinate: Literal["x=c/c_theta"]
    positive_production_domain: Literal["x>3/4"]
    ray_factor: Literal["psi(x)=(4*x-3)/x^4"]
    saturation_factorization: Literal["theta(c*w)=Theta(w)*psi(x)"]
    ray_derivative: Literal["psi_prime(x)=12*(1-x)/x^5"]
    unique_positive_production_maximum: Literal["x=1"]
    maximum_value: Literal["psi(1)=1"]
    maximum_derivative: Literal["psi_prime(1)=0"]
    maximizing_state: Literal["u_star=c_theta*w"]
    production_at_maximum: Literal["R_star=16*nu^3*D^3/(27*S^2)"]
    production_at_maximum_positive: Literal[True]


class ImplicitRootLedger(StrictCertificateModel):
    function: Literal["q(z)=(1+z)*exp(-z)"]
    endpoint: Literal["q(0)=1"]
    derivative: Literal["q_prime(z)=-z*exp(-z)<0_for_z>0"]
    limit: Literal["limit_z_to_infinity_q(z)=0"]
    theta_range: Literal["0<Theta(w)<1"]
    root_definition: Literal["(1+z_star)*exp(-z_star)=Theta(w)"]
    unique_positive_root: Literal[True]
    numerical_root_used: Literal[False]
    reference_enstrophy: Literal["E_ref=E_star*exp(-z_star)"]
    reference_strictly_below_state: Literal["0<E_ref<E_star"]


class ContactLedger(StrictCertificateModel):
    periodic_side_length: Literal["L=2*pi"]
    efficiency: Literal["Acal=L*nu*R/E^2"]
    saturation: Literal["theta=nu^3*R/(gamma*E^3)"]
    scale_conversion: Literal["theta=(nu^2/(gamma*L))*Acal/E"]
    barrier_coefficient: Literal["C0=gamma*L*E_ref/nu^2"]
    barrier_gap: Literal["F=Acal-C0*(1+log(E/E_ref))"]
    state_log_ratio: Literal["log(E_star/E_ref)=z_star"]
    state_saturation: Literal["theta(u_star)=Theta(w)"]
    exact_contact: Literal["F(0)=0"]
    shape_stationarity: Literal["DlogTheta(w)=0_in_X*"]
    ray_stationarity: Literal["psi_prime(1)=0"]
    full_saturation_stationarity: Literal["Dlogtheta(u_star)=0_in_X*"]
    full_saturation_stationarity_transfer: Literal[
        "Dlogtheta(c_theta*w)=(1/c_theta)*DlogTheta(w)=0_in_X*"
    ]
    full_saturation_derivative: Literal["d_dt_log_theta(u(t))|0=0"]
    efficiency_derivative: Literal["Acal_prime(0)=Acal_star*R_star/E_star"]
    barrier_derivative: Literal["d_dt_barrier(0)=C0*R_star/E_star"]
    gap_derivative: Literal["F_prime(0)=Acal_star*z_star/(1+z_star)*R_star/E_star>0"]
    material_q: Literal["Q=E*E_second-2*R^2"]
    logarithmic_material_identity: Literal["d_dt_log_theta=(R/E)*(Q/R^2-1)"]
    stationary_material_q: Literal["Q_star=R_star^2"]
    adverse_defect: Literal["G=C0*R^2-Acal*Q"]
    defect_identity: Literal["(Acal*E^3/(L*nu))*F_prime=Acal*(E*E_second-2*R^2)-C0*R^2=-G"]
    defect_at_state: Literal["G(u_star)=-C0*z_star*R_star^2"]
    adverse_sign: Literal["G(u_star)<0"]
    e_second_convolution_used: Literal[False]


class CanonicalBoundaryLedger(StrictCertificateModel):
    constructed_reference: Literal["E_ref=E_star*exp(-z_star)<E_star"]
    actual_launch_initial_enstrophy: Literal["u(0)=u_star_and_E0=E(u_star)=E_star"]
    canonical_launch_coefficient: Literal["C0_launch=gamma*L*E_star/nu^2"]
    launch_efficiency: Literal["Acal(u_star)=Theta(w)*C0_launch<C0_launch"]
    canonical_launch_position: Literal["u_star_starts_strictly_below_canonical_barrier"]
    canonical_first_contact_certified: Literal[False]
    reachability_from_reference_enstrophy_certified: Literal[False]
    all_state_all_reference_obstruction_only: Literal[True]


class TruthBoundary(StrictCertificateModel):
    exact_theta_root_bound_certified: Literal[True]
    exact_ray_optimum_certified: Literal[True]
    unique_implicit_positive_z_certified: Literal[True]
    numerical_z_used: Literal[False]
    exact_state_reference_contact_certified: Literal[True]
    exact_adverse_contact_sign_certified: Literal[True]
    all_state_all_reference_instantaneous_inequality_refuted: Literal[True]
    realized_canonical_first_contact_certified: Literal[False]
    history_reachability_restricted_condition_refuted: Literal[False]
    e_second_convolution_used: Literal[False]
    blowup_certified: Literal[False]
    global_continuation_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_STATE_REFERENCE_CONTACT_OBSTRUCTION_ONLY"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    root_bound: RootBoundLedger
    ray: RayLedger
    implicit_root: ImplicitRootLedger
    contact: ContactLedger
    canonical_boundary: CanonicalBoundaryLedger
    truth: TruthBoundary


class B180StateReferenceContactObstructionCertificate(StrictCertificateModel):
    schema_version: Literal["b180-state-reference-contact-obstruction-v1"]
    source: SourceLedger
    root_bound: RootBoundLedger
    ray: RayLedger
    implicit_root: ImplicitRootLedger
    contact: ContactLedger
    canonical_boundary: CanonicalBoundaryLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            root_bound=self.root_bound,
            ray=self.ray,
            implicit_root=self.implicit_root,
            contact=self.contact,
            canonical_boundary=self.canonical_boundary,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B180 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B180EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b180-state-reference-contact-obstruction-summary-v1"]
    scope: Literal["exact_state_reference_contact_obstruction_only"]
    artifacts: tuple[EvidenceArtifact, EvidenceArtifact, EvidenceArtifact, EvidenceArtifact]
    mathematical_sha256: Sha256Digest
    theta_upper: Literal["Theta(w)<1/51200<1"]
    contact_sign: Literal["F_prime(0)>0_and_G(u_star)<0"]
    canonical_boundary: Literal["E_ref<E_star_so_no_realized_canonical_first_contact_is_certified"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B180 artifact set drifted")
        return self


class B180DependencyPaths(StrictCertificateModel):
    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required sealed B180 dependency is missing: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required sealed B180 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_sha256))
    return tuple(rows)


def _execution_closure_artifacts(root: Path) -> tuple[ExecutionClosureArtifact, ...]:
    rows: list[ExecutionClosureArtifact] = []
    for role, module, relative_path, expected_sha256 in EXPECTED_EXECUTION_CLOSURE:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(
                f"required B180 execution-closure artifact is missing: {relative_path}"
            )
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required B180 execution-closure artifact drifted: {relative_path}")
        rows.append(
            ExecutionClosureArtifact(
                role=role,
                module=module,
                path=relative_path,
                sha256=observed_sha256,
            )
        )
    return tuple(rows)


def _dependency_path(root: Path, role: DependencyRole) -> Path:
    for expected_role, relative_path, _ in EXPECTED_DEPENDENCIES:
        if expected_role == role:
            return root / relative_path
    raise ValueError(f"unknown B180 dependency role: {role}")


def _rehash_summary_artifacts(root: Path, artifacts: tuple[SummaryArtifact, ...]) -> None:
    for artifact in artifacts:
        path = root / artifact.path
        if not path.is_file():
            raise FileNotFoundError(f"sealed summary artifact is missing: {artifact.path}")
        if sha256(path) != artifact.sha256:
            raise ValueError(f"sealed summary artifact drifted: {artifact.path}")


def _strict_dependency_replay(root: Path) -> None:
    b168 = B168CertificateReplay.model_validate_json(
        _dependency_path(root, "b168_certificate").read_text(), strict=True
    )
    b168_summary = B168SummaryReplay.model_validate_json(
        _dependency_path(root, "b168_summary").read_text(), strict=True
    )
    b170 = B170CertificateReplay.model_validate_json(
        _dependency_path(root, "b170_certificate").read_text(), strict=True
    )
    b170_summary = B170SummaryReplay.model_validate_json(
        _dependency_path(root, "b170_summary").read_text(), strict=True
    )
    b175 = B175CertificateReplay.model_validate_json(
        _dependency_path(root, "b175_certificate").read_text(), strict=True
    )
    b175_summary = B175SummaryReplay.model_validate_json(
        _dependency_path(root, "b175_summary").read_text(), strict=True
    )
    b179 = B179CertificateReplay.model_validate_json(
        _dependency_path(root, "b179_certificate").read_text(), strict=True
    )
    b179_summary = B179SummaryReplay.model_validate_json(
        _dependency_path(root, "b179_summary").read_text(), strict=True
    )
    if (
        Fraction(
            b168.interpolation.pi_upper_numerator,
            b168.interpolation.pi_upper_denominator,
        )
        != PI_UPPER
    ):
        raise ValueError("B168 does not supply the expected exact pi enclosure")
    _rehash_summary_artifacts(root, b168_summary.artifacts)
    _rehash_summary_artifacts(root, b170_summary.artifacts)
    _rehash_summary_artifacts(
        root,
        tuple(SummaryArtifact(path=row.path, sha256=row.sha256) for row in b175_summary.artifacts),
    )
    _rehash_summary_artifacts(
        root,
        tuple(SummaryArtifact(path=row.path, sha256=row.sha256) for row in b179_summary.artifacts),
    )
    if b170_summary.mathematical_sha256 != b170.mathematical_sha256:
        raise ValueError("sealed B170 certificate and summary disagree")
    if b175_summary.mathematical_sha256 != b175.mathematical_sha256:
        raise ValueError("sealed B175 certificate and summary disagree")
    if b179_summary.mathematical_sha256 != b179.mathematical_sha256:
        raise ValueError("sealed B179 certificate and summary disagree")
    if b170.quadratic.dissipation_gate.upper.as_fraction() != CENTER_DISSIPATION_UPPER:
        raise ValueError("B170 center dissipation upper bound drifted")
    if b170.stretching.target.lower.as_fraction() != CENTER_STRETCHING_LOWER:
        raise ValueError("B170 center stretching lower bound drifted")
    if b170.stretching.target.upper.as_fraction() != CENTER_STRETCHING_UPPER:
        raise ValueError("B170 center stretching upper bound drifted")
    if b175.d3.total_radius.as_fraction() != TOTAL_RADIUS:
        raise ValueError("B175 total root radius drifted")
    if b175.d3.cubic_constant.as_fraction() != CUBIC_CONSTANT:
        raise ValueError("B175 cubic constant drifted")
    if b175.d3.enstrophy_floor.as_fraction() != ENSTROPHY_LOWER:
        raise ValueError("B175 enstrophy floor drifted")
    if b175.d3.dissipation_floor.as_fraction() != DISSIPATION_LOWER:
        raise ValueError("B175 dissipation floor drifted")
    if b175.d3.stretching_floor.as_fraction() != ROOT_STRETCHING_LOWER:
        raise ValueError("B175 stretching floor drifted")


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = _dependency_artifacts(root)
    execution_closure = _execution_closure_artifacts(root)
    _strict_dependency_replay(root)
    return SourceLedger(
        sealed_b168_commit=SEALED_B168_COMMIT,
        sealed_b170_commit=SEALED_B170_COMMIT,
        sealed_b175_commit=SEALED_B175_COMMIT,
        sealed_b179_commit=SEALED_B179_COMMIT,
        dependencies=dependencies,
        execution_closure=execution_closure,
        every_dependency_byte_locked=True,
        dependency_certificates_strictly_reparsed=True,
        dependency_summaries_strictly_reparsed=True,
        dependency_summary_artifacts_rehashed=True,
        dependency_replay_uses_local_models_only=True,
        every_executed_package_import_byte_locked=True,
        b180_module_locked_as_promoted_python_source=True,
        root_bounds_reconstructed_from_dependencies=True,
    )


def _root_bound_ledger() -> RootBoundLedger:
    return RootBoundLedger(
        torus="T3=(R/(2*pi*Z))^3",
        gamma="gamma=27/(8*pi^4)",
        theta_shape_formula="Theta(w)=pi^4*S(w)^4/(32*e(w)^3*D(w)^3)",
        pi_upper=ExactRational.from_fraction(PI_UPPER),
        pi_fourth_coarse_upper=PI_FOURTH_COARSE_UPPER,
        total_radius=ExactRational.from_fraction(TOTAL_RADIUS),
        radius_coarse_upper=ExactRational.from_fraction(RADIUS_COARSE_UPPER),
        cubic_constant=ExactRational.from_fraction(CUBIC_CONSTANT),
        enstrophy_lower=ExactRational.from_fraction(ENSTROPHY_LOWER),
        dissipation_lower=ExactRational.from_fraction(DISSIPATION_LOWER),
        center_dissipation_upper=ExactRational.from_fraction(CENTER_DISSIPATION_UPPER),
        dissipation_coarse_upper=DISSIPATION_COARSE_UPPER,
        sqrt_dissipation_coarse_upper=SQRT_DISSIPATION_COARSE_UPPER,
        center_stretching_lower=ExactRational.from_fraction(CENTER_STRETCHING_LOWER),
        center_stretching_upper=ExactRational.from_fraction(CENTER_STRETCHING_UPPER),
        stretching_loss_formula="Ccub*(3*4*R+3*2*R^2+R^3)",
        stretching_loss_upper=ExactRational.from_fraction(STRETCHING_LOSS_COARSE_UPPER),
        root_stretching_lower=ExactRational.from_fraction(ROOT_STRETCHING_LOWER),
        root_stretching_upper=ExactRational.from_fraction(ROOT_STRETCHING_UPPER),
        root_stretching_coarse_upper=ExactRational.from_fraction(ROOT_STRETCHING_COARSE_UPPER),
        theta_coarse_upper=ExactRational.from_fraction(THETA_COARSE_UPPER),
        stretching_minus_upper_not_used_as_root_upper=True,
        theta_strictly_between_zero_and_one=True,
    )


def _ray_ledger() -> RayLedger:
    return RayLedger(
        shape_data="e=E(w)>0_S=S(w)>0_D=(w,Lambda*w)E>0",
        ray_energy="E(c*w)=e*c^2",
        ray_production="R(c*w)=S*c^3-nu*D*c^2",
        amplitude="c>0",
        ray_optimum="c_theta=4*nu*D/(3*S)",
        ray_coordinate="x=c/c_theta",
        positive_production_domain="x>3/4",
        ray_factor="psi(x)=(4*x-3)/x^4",
        saturation_factorization="theta(c*w)=Theta(w)*psi(x)",
        ray_derivative="psi_prime(x)=12*(1-x)/x^5",
        unique_positive_production_maximum="x=1",
        maximum_value="psi(1)=1",
        maximum_derivative="psi_prime(1)=0",
        maximizing_state="u_star=c_theta*w",
        production_at_maximum="R_star=16*nu^3*D^3/(27*S^2)",
        production_at_maximum_positive=True,
    )


def _implicit_root_ledger() -> ImplicitRootLedger:
    return ImplicitRootLedger(
        function="q(z)=(1+z)*exp(-z)",
        endpoint="q(0)=1",
        derivative="q_prime(z)=-z*exp(-z)<0_for_z>0",
        limit="limit_z_to_infinity_q(z)=0",
        theta_range="0<Theta(w)<1",
        root_definition="(1+z_star)*exp(-z_star)=Theta(w)",
        unique_positive_root=True,
        numerical_root_used=False,
        reference_enstrophy="E_ref=E_star*exp(-z_star)",
        reference_strictly_below_state="0<E_ref<E_star",
    )


def _contact_ledger() -> ContactLedger:
    return ContactLedger(
        periodic_side_length="L=2*pi",
        efficiency="Acal=L*nu*R/E^2",
        saturation="theta=nu^3*R/(gamma*E^3)",
        scale_conversion="theta=(nu^2/(gamma*L))*Acal/E",
        barrier_coefficient="C0=gamma*L*E_ref/nu^2",
        barrier_gap="F=Acal-C0*(1+log(E/E_ref))",
        state_log_ratio="log(E_star/E_ref)=z_star",
        state_saturation="theta(u_star)=Theta(w)",
        exact_contact="F(0)=0",
        shape_stationarity="DlogTheta(w)=0_in_X*",
        ray_stationarity="psi_prime(1)=0",
        full_saturation_stationarity="Dlogtheta(u_star)=0_in_X*",
        full_saturation_stationarity_transfer=(
            "Dlogtheta(c_theta*w)=(1/c_theta)*DlogTheta(w)=0_in_X*"
        ),
        full_saturation_derivative="d_dt_log_theta(u(t))|0=0",
        efficiency_derivative="Acal_prime(0)=Acal_star*R_star/E_star",
        barrier_derivative="d_dt_barrier(0)=C0*R_star/E_star",
        gap_derivative="F_prime(0)=Acal_star*z_star/(1+z_star)*R_star/E_star>0",
        material_q="Q=E*E_second-2*R^2",
        logarithmic_material_identity="d_dt_log_theta=(R/E)*(Q/R^2-1)",
        stationary_material_q="Q_star=R_star^2",
        adverse_defect="G=C0*R^2-Acal*Q",
        defect_identity=("(Acal*E^3/(L*nu))*F_prime=Acal*(E*E_second-2*R^2)-C0*R^2=-G"),
        defect_at_state="G(u_star)=-C0*z_star*R_star^2",
        adverse_sign="G(u_star)<0",
        e_second_convolution_used=False,
    )


def _canonical_boundary_ledger() -> CanonicalBoundaryLedger:
    return CanonicalBoundaryLedger(
        constructed_reference="E_ref=E_star*exp(-z_star)<E_star",
        actual_launch_initial_enstrophy="u(0)=u_star_and_E0=E(u_star)=E_star",
        canonical_launch_coefficient="C0_launch=gamma*L*E_star/nu^2",
        launch_efficiency="Acal(u_star)=Theta(w)*C0_launch<C0_launch",
        canonical_launch_position="u_star_starts_strictly_below_canonical_barrier",
        canonical_first_contact_certified=False,
        reachability_from_reference_enstrophy_certified=False,
        all_state_all_reference_obstruction_only=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_theta_root_bound_certified=True,
        exact_ray_optimum_certified=True,
        unique_implicit_positive_z_certified=True,
        numerical_z_used=False,
        exact_state_reference_contact_certified=True,
        exact_adverse_contact_sign_certified=True,
        all_state_all_reference_instantaneous_inequality_refuted=True,
        realized_canonical_first_contact_certified=False,
        history_reachability_restricted_condition_refuted=False,
        e_second_convolution_used=False,
        blowup_certified=False,
        global_continuation_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_STATE_REFERENCE_CONTACT_OBSTRUCTION_ONLY",
    )


def build_b180_state_reference_contact_obstruction(
    paths: B180DependencyPaths,
) -> B180StateReferenceContactObstructionCertificate:
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        root_bound=_root_bound_ledger(),
        ray=_ray_ledger(),
        implicit_root=_implicit_root_ledger(),
        contact=_contact_ledger(),
        canonical_boundary=_canonical_boundary_ledger(),
        truth=_truth_boundary(),
    )
    return B180StateReferenceContactObstructionCertificate(
        schema_version="b180-state-reference-contact-obstruction-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b180_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B180EvidenceSummary:
    certificate = B180StateReferenceContactObstructionCertificate.model_validate_json(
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
    return B180EvidenceSummary(
        schema_version="b180-state-reference-contact-obstruction-summary-v1",
        scope="exact_state_reference_contact_obstruction_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        theta_upper="Theta(w)<1/51200<1",
        contact_sign="F_prime(0)>0_and_G(u_star)<0",
        canonical_boundary="E_ref<E_star_so_no_realized_canonical_first_contact_is_certified",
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
        certificate = build_b180_state_reference_contact_obstruction(
            B180DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b180_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
