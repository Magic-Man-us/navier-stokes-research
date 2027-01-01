from __future__ import annotations

import argparse
import hashlib
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import GridSize, RandomSeed

type ComplexArray = npt.NDArray[np.complex128]
type RealArray = npt.NDArray[np.float64]
type Helicity = Literal[-1, 1]
type HelicitySchedule = tuple[
    Helicity,
    Helicity,
    Helicity,
    Helicity,
    Helicity,
    Helicity,
    Helicity,
    Helicity,
]
type EnergySchedule = tuple[float, float, float, float, float, float, float, float]
type PhaseSchedule = tuple[float, float, float, float, float]
type SearchValue = tuple[float, int, ShapeParameters]
type RandomBatchPayload = tuple[B202PilotConfig, tuple[int, ...]]
type LocalSearchPayload = tuple[B202PilotConfig, int, SearchValue]
type ObservationSource = Literal["b192", "b196"]
type EvidenceRole = Literal[
    "b192_source",
    "b192_pilot",
    "b196_source",
    "b196_pilot",
    "b185_source",
    "spectral_source",
]

DEFAULT_SEED: RandomSeed = 202_000
DEFAULT_GRID_SIZE: GridSize = 20
DEFAULT_CANDIDATES = 512
DEFAULT_LOCAL_STARTS = 8
DEFAULT_LOCAL_STEPS = 512
DEFAULT_WORKERS = 8
DEFAULT_BANDWIDTH = 2
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_VISCOSITY = 1.0
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
NEAR_SATURATION_THRESHOLD = 0.9
RECOMPUTATION_TOLERANCE = 2.0e-12

SUPPORT: tuple[
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
] = (
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, 0, 1),
    (1, 1, 1),
    (2, 1, 0),
    (2, 1, 1),
)

EXPECTED_DEPENDENCIES: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "b192_source",
        "src/ns_persistence/experiments/centered_transfer_localization_scout.py",
    ),
    (
        "b192_pilot",
        "research/runs/b192-centered-transfer-localization-scout/b192-pilot.json",
    ),
    (
        "b196_source",
        "src/ns_persistence/experiments/centered_transfer_trajectory_scout.py",
    ),
    (
        "b196_pilot",
        "research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json",
    ),
    (
        "b185_source",
        "src/ns_persistence/experiments/genuine_3d_accumulated_action_search.py",
    ),
    ("spectral_source", "src/ns_persistence/spectral.py"),
)
EXPECTED_DEPENDENCY_HASHES: tuple[Sha256Digest, ...]

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
UnitScalar = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

EXPECTED_DEPENDENCY_HASHES = (
    "78250e8ef1ce1c8aaf88080c2344af91027a4ecf710d1a9331771df573568740",
    "bca49c4ff5095dbe0a2728de1947a6746982a35334890f1499f94f2dc887cb17",
    "4e0730de593b1fe907e6cea1a2b58b2fd2e5e6dfcbcef830902298fe7f66cc47",
    "20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8",
    "42679908ada3ad65870a6b3576e26d37d8eb4d4de189fef0c475c912ba108b66",
    "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
)


class _B202Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B202PilotConfig(_B202Model):
    seed: RandomSeed = DEFAULT_SEED
    grid_size: Literal[20] = 20
    candidates: Annotated[int, Strict(), Field(ge=8, le=4096)] = DEFAULT_CANDIDATES
    local_starts: Annotated[int, Strict(), Field(ge=1, le=32)] = DEFAULT_LOCAL_STARTS
    local_steps: Annotated[int, Strict(), Field(ge=1, le=4096)] = DEFAULT_LOCAL_STEPS
    workers: Annotated[int, Strict(), Field(ge=1, le=16)] = DEFAULT_WORKERS
    active_bandwidth: Literal[2] = 2
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE

    @model_validator(mode="after")
    def memory_safe_full_convolution(self) -> Self:
        if self.local_starts > self.candidates:
            raise ValueError("local starts cannot exceed the deterministic candidate count")
        if 6 * self.active_bandwidth >= self.grid_size:
            raise ValueError("strict dealiasing must retain the full quadratic support")
        if self.viscosity != DEFAULT_VISCOSITY or self.side_length != DEFAULT_SIDE_LENGTH:
            raise ValueError("B202 pins the side-2pi unit-viscosity normalization")
        return self


class DependencyArtifact(_B202Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class TheoremLedger(_B202Model):
    definitions: Literal["x=D/(2E)_V=Q3/D-x_C=2*(T-x*S)/D_n=N-S*u/(2E)_A_c=(n,L*n)/(D*E)"]
    spectral_direction: Literal["w=L^(3/2)u-x*L^(1/2)u"]
    exact_norms: Literal["norm(w)^2=D*V_norm(L^(1/2)n)^2=D*E*A_c"]
    exact_pairing: Literal["inner(w,L^(1/2)n)=D*C/2"]
    residual_identity: Literal[
        "rho=C^2/(4*E*A_c*V)=cos_angle_squared_and_"
        "min_b_norm(L^(1/2)n-b*w)^2/norm(L^(1/2)n)^2=1-rho"
    ]
    residual_minimizer: Literal["b_star=C/(2*V)"]
    universal_bound: Literal["0<=rho<=1_when_E_A_c_V_are_positive"]
    degenerate_extension: Literal["if_A_c*V=0_then_C=0_and_rho_is_extended_as_zero"]
    equality_centered_form: Literal["rho=1_iff_n=b_star*(L-x)*u_in_H1"]
    euler_orthogonality: Literal["inner(u,N)=0"]
    equality_nonlinear_eigenstate: Literal["for_C>0_rho=1_iff_N=beta*(L-E/H)*u_with_beta>0"]
    equality_stretching_corollary: Literal[
        "every_positive_nondegenerate_rho=1_state_has_S=beta*(D-2*E^2/H)>0"
    ]
    zero_stretching_exclusion: Literal[
        "S=0_classes_including_planar_2D_flows_cannot_be_positive_nondegenerate_rho=1_states"
    ]
    vorticity_orthogonality: Literal["inner(N,curl(u))=0"]
    homochiral_exclusion: Literal[
        "strictly_homochiral_fields_cannot_be_positive_nondegenerate_rho=1_states"
    ]
    degenerate_boundary: Literal[
        "single_shell_Beltrami_and_shear_states_have_V=0_and_lie_outside_the_rho_domain"
    ]
    fixed_shape_scaling: Literal["for_u=a*v_a>0_E=a^2*e_C=a*c_V=V_v_A_c=A_c_v_rho(a*v)=rho(v)"]
    amplitude_optimizer: Literal["every_a>0_is_a_rho_maximizer_and_no_unique_amplitude_exists"]
    orientation: Literal["u_to_minus_u_flips_C_and_preserves_E_V_A_c_rho"]
    uniform_gap_hypothesis: Literal["rho<=kappa<1_on_every_state_of_an_upward_episode"]
    improved_pointwise_bound: Literal["C<=2*sqrt(kappa*E*A_c*V)"]
    episode_variables: Literal["ell=log(q)_Y=nu*integral_V_dt_J=nu^-1*integral_E*A_c_dt"]
    episode_inequality: Literal["ell+2*Y<=2*sqrt(kappa*Y*J)"]
    improved_toll: Literal["J>=2*log(q)/kappa"]
    b201_tuned_ray: Literal[
        "for_C>0_choose_a=4*nu*V/C_then_log_x_rate=2*nu*V_and_"
        "square_residual_over_log_rate=2*(1-rho)/rho"
    ]
    exact_eigenstate_consequence: Literal[
        "a_positive_nondegenerate_exact_eigenstate_can_be_scaled_to_beta=2*nu_"
        "and_then_has_zero_B201_square_residual_and_positive_log_x_rate"
    ]
    exact_eigenstate_consequence_is_conditional: Literal[True]
    theorem_scope: Literal["conditional_uniform_instantaneous_gap_implication_only"]


class ShapeParameters(_B202Model):
    helicities: HelicitySchedule
    energy_shares: EnergySchedule
    phases: PhaseSchedule

    @model_validator(mode="after")
    def valid_projective_shape(self) -> Self:
        if any(share <= 0.0 for share in self.energy_shares):
            raise ValueError("every representative Fourier mode must remain active")
        if not math.isclose(sum(self.energy_shares), 1.0, rel_tol=0.0, abs_tol=2.0e-15):
            raise ValueError("projective energy shares must sum to one")
        if any(not 0.0 <= phase < 2.0 * math.pi for phase in self.phases):
            raise ValueError("gauge-fixed phases must lie in [0,2pi)")
        return self


class FieldAudit(_B202Model):
    support_rank: Literal[3]
    hermitian_error: NonnegativeScalar
    divergence_error: NonnegativeScalar
    zero_mode_error: NonnegativeScalar
    strict_mask_error: NonnegativeScalar

    @model_validator(mode="after")
    def strict_field(self) -> Self:
        if max(self.hermitian_error, self.divergence_error) > 1.0e-10:
            raise ValueError("B202 Fourier reality or transversality drifted")
        if self.zero_mode_error != 0.0 or self.strict_mask_error != 0.0:
            raise ValueError("B202 mean-zero or strict-mask support drifted")
        return self


class ResidualDiagnostics(_B202Model):
    kinetic_energy: PositiveScalar
    enstrophy: PositiveScalar
    dissipation: PositiveScalar
    third_stokes: PositiveScalar
    stretching: FiniteScalar
    transfer: FiniteScalar
    x: PositiveScalar
    variance: PositiveScalar
    centered_transfer: FiniteScalar
    centered_action: PositiveScalar
    rho: UnitScalar
    residual_ratio: UnitScalar
    residual_minimizer: FiniteScalar
    kinetic_centroid: PositiveScalar
    nonlinear_h1_norm_squared: PositiveScalar
    nonlinear_eigenvalue: FiniteScalar
    nonlinear_eigen_alignment: UnitScalar
    nonlinear_eigen_residual_ratio: UnitScalar

    @model_validator(mode="after")
    def reconstructs_residual_geometry(self) -> Self:
        x = self.dissipation / (2.0 * self.enstrophy)
        variance = self.third_stokes / self.dissipation - x
        centered_transfer = 2.0 * self.transfer / self.dissipation - (
            self.stretching / self.enstrophy
        )
        rho = centered_transfer**2 / (4.0 * self.enstrophy * self.centered_action * variance)
        kinetic_centroid = self.enstrophy / self.kinetic_energy
        eigen_denominator = (
            self.third_stokes
            - 2.0 * kinetic_centroid * self.dissipation
            + 2.0 * kinetic_centroid**2 * self.enstrophy
        )
        eigen_numerator = self.transfer - kinetic_centroid * self.stretching
        eigenvalue = eigen_numerator / eigen_denominator
        eigen_alignment = eigen_numerator**2 / (self.nonlinear_h1_norm_squared * eigen_denominator)
        if self.x != x or self.variance != variance or self.centered_transfer != centered_transfer:
            raise ValueError("B202 centered diagnostic algebra drifted")
        if self.rho != rho or self.residual_ratio != 1.0 - rho:
            raise ValueError("B202 residual ratio drifted")
        if self.residual_minimizer != centered_transfer / (2.0 * variance):
            raise ValueError("B202 least-squares minimizer drifted")
        if self.kinetic_centroid != kinetic_centroid:
            raise ValueError("B202 kinetic centroid drifted")
        if self.nonlinear_eigenvalue != eigenvalue:
            raise ValueError("B202 nonlinear eigenvalue drifted")
        if (
            self.nonlinear_eigen_alignment != eigen_alignment
            or self.nonlinear_eigen_residual_ratio != 1.0 - eigen_alignment
        ):
            raise ValueError("B202 nonlinear eigen-residual geometry drifted")
        return self


class StateObservation(_B202Model):
    source: ObservationSource
    label: Annotated[str, Strict(), Field(min_length=1, max_length=80)]
    grid_size: GridSize
    primary: ResidualDiagnostics
    direct: ResidualDiagnostics
    maximum_relative_recomputation_error: NonnegativeScalar
    audit: FieldAudit

    @model_validator(mode="after")
    def independent_recomputation_agrees(self) -> Self:
        error = _diagnostic_relative_error(self.primary, self.direct)
        if self.maximum_relative_recomputation_error != error:
            raise ValueError("B202 independent recomputation error drifted")
        if error > RECOMPUTATION_TOLERANCE:
            raise ValueError("B202 independent nonlinear recomputation disagrees")
        return self


class B201TunedRay(_B202Model):
    amplitude_over_viscosity: PositiveScalar
    log_x_rate_over_viscosity: PositiveScalar
    square_residual_density_over_viscosity: NonnegativeScalar
    square_residual_over_log_rate: NonnegativeScalar


class SearchCandidate(_B202Model):
    initial_candidate_index: NonnegativeInteger
    local_restart_rank: NonnegativeInteger
    orientation: Literal[-1, 1]
    parameters: ShapeParameters
    primary: ResidualDiagnostics
    direct: ResidualDiagnostics
    b201_tuned_ray: B201TunedRay
    maximum_relative_recomputation_error: NonnegativeScalar
    audit: FieldAudit

    @model_validator(mode="after")
    def oriented_candidate_reconstructs(self) -> Self:
        if self.primary.centered_transfer <= 0.0:
            raise ValueError("stored search candidates must use the upward orientation")
        error = _diagnostic_relative_error(self.primary, self.direct)
        if self.maximum_relative_recomputation_error != error:
            raise ValueError("B202 search recomputation error drifted")
        if error > RECOMPUTATION_TOLERANCE:
            raise ValueError("B202 search primary/direct paths disagree")
        amplitude = 4.0 * self.primary.variance / self.primary.centered_transfer
        log_rate = 2.0 * self.primary.variance
        residual_density = (
            amplitude**2
            * self.primary.enstrophy
            * self.primary.centered_action
            * self.primary.residual_ratio
        )
        residual_over_log_rate = 2.0 * self.primary.residual_ratio / self.primary.rho
        expected = B201TunedRay(
            amplitude_over_viscosity=amplitude,
            log_x_rate_over_viscosity=log_rate,
            square_residual_density_over_viscosity=residual_density,
            square_residual_over_log_rate=residual_over_log_rate,
        )
        if self.b201_tuned_ray != expected:
            raise ValueError("B202 B201-tuned ray diagnostics drifted")
        return self


class SearchSummary(_B202Model):
    family: Literal["connected_rank_three_multishell_ladder_with_single_shell_bifurcation_seeds"]
    parallel_backend: Literal["deterministic_thread_pool"]
    random_candidates: PositiveInteger
    local_starts: PositiveInteger
    local_steps_per_start: PositiveInteger
    workers: PositiveInteger
    best_candidate: SearchCandidate
    best_rho_objective: UnitScalar
    best_b201_square_residual_over_log_rate: NonnegativeScalar
    near_saturation_threshold: UnitScalar
    near_saturator_found: bool
    result: Literal["near_saturator_found", "bounded_search_no_near_saturator"]

    @model_validator(mode="after")
    def decision_matches_best(self) -> Self:
        if self.near_saturation_threshold != NEAR_SATURATION_THRESHOLD:
            raise ValueError("B202 near-saturation threshold drifted")
        if self.best_rho_objective != self.best_candidate.primary.rho:
            raise ValueError("B202 rho objective drifted")
        if (
            self.best_b201_square_residual_over_log_rate
            != self.best_candidate.b201_tuned_ray.square_residual_over_log_rate
        ):
            raise ValueError("B202 tuned B201 residual ratio drifted")
        found = self.best_candidate.primary.rho >= self.near_saturation_threshold
        if self.near_saturator_found != found:
            raise ValueError("B202 near-saturation flag drifted")
        expected = "near_saturator_found" if found else "bounded_search_no_near_saturator"
        if self.result != expected:
            raise ValueError("B202 bounded-search result drifted")
        return self


class TruthBoundary(_B202Model):
    exact_rho_bound_proved: Literal[True]
    conditional_improved_toll_proved: Literal[True]
    amplitude_invariance_proved: Literal[True]
    numerical_reconnaissance_only_for_uniform_gap: Literal[True]
    finite_search_exhaustive_only_for_declared_candidates_and_optimizer: Literal[True]
    exact_positive_nondegenerate_eigenstate_certified: Literal[False]
    positive_episode_residual_gap_refuted: Literal[False]
    uniform_kappa_below_one_proved: Literal[False]
    trajectory_history_bound_proved: Literal[False]
    all_data_continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B202PilotReport(_B202Model):
    schema_version: Literal["b202-instantaneous-residual-gap-scout-v1"]
    config: B202PilotConfig
    dependencies: tuple[
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
    ]
    theorem: TheoremLedger
    pinned_observations: tuple[
        StateObservation,
        StateObservation,
        StateObservation,
        StateObservation,
    ]
    search: SearchSummary
    truth: TruthBoundary

    @model_validator(mode="after")
    def binds_schedule_and_scope(self) -> Self:
        if tuple((row.role, row.path) for row in self.dependencies) != EXPECTED_DEPENDENCIES:
            raise ValueError("B202 dependency roles or paths drifted")
        if tuple(row.sha256 for row in self.dependencies) != EXPECTED_DEPENDENCY_HASHES:
            raise ValueError("B202 dependency digests drifted")
        labels = tuple(row.label for row in self.pinned_observations)
        if labels != ("b192_lambda1.5_N48", "b192_lambda2_N48", "b196_fine_t0", "b196_fine_T"):
            raise ValueError("B202 pinned observation schedule drifted")
        if (
            self.search.random_candidates,
            self.search.local_starts,
            self.search.local_steps_per_start,
            self.search.workers,
        ) != (
            self.config.candidates,
            self.config.local_starts,
            self.config.local_steps,
            self.config.workers,
        ):
            raise ValueError("B202 search provenance drifted")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _operators(grid_size: GridSize, config: B202PilotConfig) -> SpectralOperators:
    return SpectralOperators(
        SpectralRunConfig(
            grid_size=grid_size,
            viscosity=config.viscosity,
            side_length=config.side_length,
            seed=config.seed,
            active_bandwidth=config.active_bandwidth,
            absolute_tolerance=config.absolute_tolerance,
            relative_tolerance=config.relative_tolerance,
        )
    )


def _mode_index(mode: tuple[int, int, int], grid_size: GridSize) -> tuple[int, int, int]:
    return mode[0] % grid_size, mode[1] % grid_size, mode[2] % grid_size


def _helical_basis(mode: tuple[int, int, int], helicity: Helicity) -> npt.NDArray[np.complex128]:
    wave = np.asarray(mode, dtype=np.float64)
    direction = wave / np.linalg.norm(wave)
    anchor = np.asarray((0.0, 0.0, 1.0), dtype=np.float64)
    if abs(float(np.dot(direction, anchor))) > 0.9:
        anchor = np.asarray((0.0, 1.0, 0.0), dtype=np.float64)
    first = np.cross(direction, anchor)
    first /= np.linalg.norm(first)
    second = np.cross(direction, first)
    return np.asarray((first + 1j * helicity * second) / math.sqrt(2.0), dtype=np.complex128)


def _field(operators: SpectralOperators, parameters: ShapeParameters) -> ComplexArray:
    phases = (0.0, 0.0, 0.0, *parameters.phases)
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode, helicity, share, phase in zip(
        SUPPORT,
        parameters.helicities,
        parameters.energy_shares,
        phases,
        strict=True,
    ):
        coefficient = (
            math.sqrt(share / operators.volume)
            * np.exp(1j * phase)
            * _helical_basis(mode, helicity)
        )
        state[:, *_mode_index(mode, operators.grid_size)] = coefficient
        opposite = (-mode[0], -mode[1], -mode[2])
        state[:, *_mode_index(opposite, operators.grid_size)] = np.conjugate(coefficient)
    return np.asarray(operators.project(state), dtype=np.complex128)


def _direct_nonlinear_hat(operators: SpectralOperators, field: ComplexArray) -> ComplexArray:
    projected = operators.project(field)
    velocity = operators.inverse_real(projected)
    vorticity = operators.inverse_real(operators.curl_hat(projected))
    product = np.empty_like(velocity)
    product[0] = velocity[1] * vorticity[2] - velocity[2] * vorticity[1]
    product[1] = velocity[2] * vorticity[0] - velocity[0] * vorticity[2]
    product[2] = velocity[0] * vorticity[1] - velocity[1] * vorticity[0]
    return np.asarray(operators.project(operators.forward(product)), dtype=np.complex128)


def _diagnostics(
    operators: SpectralOperators, field: ComplexArray, nonlinear: ComplexArray
) -> ResidualDiagnostics:
    laplacian = operators.wave_number_squared * field
    bi_laplacian = operators.wave_number_squared * laplacian
    kinetic_energy = 0.5 * operators.energy_inner_product(field, field)
    enstrophy = 0.5 * operators.energy_inner_product(field, laplacian)
    dissipation = operators.energy_inner_product(laplacian, laplacian)
    third_stokes = operators.energy_inner_product(laplacian, bi_laplacian)
    stretching = operators.energy_inner_product(laplacian, nonlinear)
    transfer = operators.energy_inner_product(bi_laplacian, nonlinear)
    x = dissipation / (2.0 * enstrophy)
    variance = third_stokes / dissipation - x
    centered_transfer = 2.0 * transfer / dissipation - stretching / enstrophy
    centered = nonlinear - stretching * field / (2.0 * enstrophy)
    centered_action = operators.energy_inner_product(
        centered, operators.wave_number_squared * centered
    ) / (dissipation * enstrophy)
    nonlinear_h1_norm_squared = operators.energy_inner_product(
        nonlinear, operators.wave_number_squared * nonlinear
    )
    rho = centered_transfer**2 / (4.0 * enstrophy * centered_action * variance)
    if not -1.0e-13 <= rho <= 1.0 + 1.0e-13:
        raise ValueError("B202 floating residual ratio violates its exact Cauchy bound")
    rho = min(1.0, max(0.0, rho))
    kinetic_centroid = enstrophy / kinetic_energy
    eigen_direction_h1_norm_squared = (
        third_stokes - 2.0 * kinetic_centroid * dissipation + 2.0 * kinetic_centroid**2 * enstrophy
    )
    eigen_numerator = transfer - kinetic_centroid * stretching
    eigenvalue = eigen_numerator / eigen_direction_h1_norm_squared
    eigen_alignment = eigen_numerator**2 / (
        nonlinear_h1_norm_squared * eigen_direction_h1_norm_squared
    )
    if not -1.0e-13 <= eigen_alignment <= 1.0 + 1.0e-13:
        raise ValueError("B202 nonlinear eigen-residual violates its exact Cauchy bound")
    eigen_alignment = min(1.0, max(0.0, eigen_alignment))
    return ResidualDiagnostics(
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        dissipation=dissipation,
        third_stokes=third_stokes,
        stretching=stretching,
        transfer=transfer,
        x=x,
        variance=variance,
        centered_transfer=centered_transfer,
        centered_action=centered_action,
        rho=rho,
        residual_ratio=1.0 - rho,
        residual_minimizer=centered_transfer / (2.0 * variance),
        kinetic_centroid=kinetic_centroid,
        nonlinear_h1_norm_squared=nonlinear_h1_norm_squared,
        nonlinear_eigenvalue=eigenvalue,
        nonlinear_eigen_alignment=eigen_alignment,
        nonlinear_eigen_residual_ratio=1.0 - eigen_alignment,
    )


def _diagnostic_relative_error(left: ResidualDiagnostics, right: ResidualDiagnostics) -> float:
    left_values = tuple(float(value) for value in left.model_dump().values())
    right_values = tuple(float(value) for value in right.model_dump().values())
    return max(
        abs(first - second) / max(1.0, abs(first), abs(second))
        for first, second in zip(left_values, right_values, strict=True)
    )


def _audit(operators: SpectralOperators, field: ComplexArray) -> FieldAudit:
    axis = np.arange(operators.grid_size)
    opposite = field[:, (-axis) % operators.grid_size, :, :]
    opposite = opposite[:, :, (-axis) % operators.grid_size, :]
    opposite = opposite[:, :, :, (-axis) % operators.grid_size]
    active = np.max(np.abs(field), axis=0) > 1.0e-15
    active_waves = np.moveaxis(operators.wave_numbers, 0, -1)[active]
    support_rank = int(np.linalg.matrix_rank(active_waves))
    if support_rank != 3:
        raise ValueError("B202 search field lost genuine three-dimensional support")
    exact_support_rank: Literal[3] = 3
    return FieldAudit(
        support_rank=exact_support_rank,
        hermitian_error=float(np.max(np.abs(field - np.conjugate(opposite)))),
        divergence_error=float(np.max(np.abs(np.sum(operators.wave_numbers * field, axis=0)))),
        zero_mode_error=float(np.max(np.abs(field[:, 0, 0, 0]))),
        strict_mask_error=float(np.max(np.abs(field[:, ~operators.dealias_mask]))),
    )


def _observe(
    operators: SpectralOperators,
    field: ComplexArray,
    source: ObservationSource,
    label: str,
) -> StateObservation:
    primary = _diagnostics(operators, field, operators.nonlinear_hat(field))
    direct = _diagnostics(operators, field, _direct_nonlinear_hat(operators, field))
    return StateObservation(
        source=source,
        label=label,
        grid_size=operators.grid_size,
        primary=primary,
        direct=direct,
        maximum_relative_recomputation_error=_diagnostic_relative_error(primary, direct),
        audit=_audit(operators, field),
    )


def _helicity(value: np.int64) -> Helicity:
    return 1 if bool(value) else -1


def _random_parameters(seed: RandomSeed, candidate_index: int) -> ShapeParameters:
    generator = np.random.default_rng(seed)
    helicity_values = generator.integers(0, 2, size=8)
    helicities = tuple(_helicity(value) for value in helicity_values)
    if candidate_index < 48:
        epsilon = 10.0 ** (-(1 + candidate_index % 6))
        low = generator.dirichlet(np.ones(3, dtype=np.float64)) * (1.0 - epsilon)
        high = generator.dirichlet(np.ones(5, dtype=np.float64)) * epsilon
        shares_array = np.concatenate((low, high))
        helicities = (1, 1, 1, *helicities[3:])
    else:
        shares_array = generator.dirichlet(np.full(8, 0.5, dtype=np.float64))
    phases_array = generator.uniform(0.0, 2.0 * math.pi, size=5)
    shares: EnergySchedule = (
        float(shares_array[0]),
        float(shares_array[1]),
        float(shares_array[2]),
        float(shares_array[3]),
        float(shares_array[4]),
        float(shares_array[5]),
        float(shares_array[6]),
        float(shares_array[7]),
    )
    phases: PhaseSchedule = (
        float(phases_array[0]),
        float(phases_array[1]),
        float(phases_array[2]),
        float(phases_array[3]),
        float(phases_array[4]),
    )
    exact_helicities: HelicitySchedule = (
        helicities[0],
        helicities[1],
        helicities[2],
        helicities[3],
        helicities[4],
        helicities[5],
        helicities[6],
        helicities[7],
    )
    return ShapeParameters(
        helicities=exact_helicities,
        energy_shares=shares,
        phases=phases,
    )


def _residual_score_for(operators: SpectralOperators, parameters: ShapeParameters) -> float:
    field = _field(operators, parameters)
    diagnostics = _diagnostics(operators, field, operators.nonlinear_hat(field))
    return diagnostics.rho


def _random_batch(payload: RandomBatchPayload) -> tuple[SearchValue, ...]:
    config, indices = payload
    operators = _operators(config.grid_size, config)
    values: list[SearchValue] = []
    for index in indices:
        parameters = _random_parameters(config.seed + index, index)
        values.append((_residual_score_for(operators, parameters), index, parameters))
    return tuple(values)


def _propose_parameters(
    generator: np.random.Generator,
    current: ShapeParameters,
    scale: float,
) -> ShapeParameters:
    weights = np.asarray(current.energy_shares, dtype=np.float64)
    log_weights = np.log(weights) + generator.normal(0.0, scale, size=8)
    proposed_weights = np.exp(log_weights - float(np.max(log_weights)))
    proposed_weights /= float(np.sum(proposed_weights))
    proposed_phases = (
        np.asarray(current.phases, dtype=np.float64) + generator.normal(0.0, 2.0 * scale, size=5)
    ) % (2.0 * math.pi)
    helicities = list(current.helicities)
    if float(generator.random()) < 0.04:
        flipped = int(generator.integers(0, 8))
        helicities[flipped] = -helicities[flipped]
    schedule: HelicitySchedule = (
        helicities[0],
        helicities[1],
        helicities[2],
        helicities[3],
        helicities[4],
        helicities[5],
        helicities[6],
        helicities[7],
    )
    shares: EnergySchedule = (
        float(proposed_weights[0]),
        float(proposed_weights[1]),
        float(proposed_weights[2]),
        float(proposed_weights[3]),
        float(proposed_weights[4]),
        float(proposed_weights[5]),
        float(proposed_weights[6]),
        float(proposed_weights[7]),
    )
    phases: PhaseSchedule = (
        float(proposed_phases[0]),
        float(proposed_phases[1]),
        float(proposed_phases[2]),
        float(proposed_phases[3]),
        float(proposed_phases[4]),
    )
    return ShapeParameters(helicities=schedule, energy_shares=shares, phases=phases)


def _local_search(payload: LocalSearchPayload) -> SearchValue:
    config, rank, start = payload
    best_score, initial_index, best_parameters = start
    operators = _operators(config.grid_size, config)
    generator = np.random.default_rng(config.seed + 1_000_000 + rank)
    for step in range(config.local_steps):
        fraction = step / max(1, config.local_steps - 1)
        scale = 0.35 * (1.0 - fraction) + 0.005
        proposed = _propose_parameters(generator, best_parameters, scale)
        proposed_score = _residual_score_for(operators, proposed)
        if proposed_score > best_score:
            best_score = proposed_score
            best_parameters = proposed
    return best_score, initial_index, best_parameters


def _oriented_candidate(
    config: B202PilotConfig,
    restart_rank: int,
    value: SearchValue,
) -> SearchCandidate:
    _, initial_index, parameters = value
    operators = _operators(config.grid_size, config)
    field = _field(operators, parameters)
    primary = _diagnostics(operators, field, operators.nonlinear_hat(field))
    orientation: Literal[-1, 1] = 1
    if primary.centered_transfer < 0.0:
        orientation = -1
        field = -field
        primary = _diagnostics(operators, field, operators.nonlinear_hat(field))
    direct = _diagnostics(operators, field, _direct_nonlinear_hat(operators, field))
    amplitude = 4.0 * primary.variance / primary.centered_transfer
    return SearchCandidate(
        initial_candidate_index=initial_index,
        local_restart_rank=restart_rank,
        orientation=orientation,
        parameters=parameters,
        primary=primary,
        direct=direct,
        b201_tuned_ray=B201TunedRay(
            amplitude_over_viscosity=amplitude,
            log_x_rate_over_viscosity=2.0 * primary.variance,
            square_residual_density_over_viscosity=(
                amplitude**2 * primary.enstrophy * primary.centered_action * primary.residual_ratio
            ),
            square_residual_over_log_rate=(2.0 * primary.residual_ratio / primary.rho),
        ),
        maximum_relative_recomputation_error=_diagnostic_relative_error(primary, direct),
        audit=_audit(operators, field),
    )


def _partition_indices(count: int, workers: int) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(range(worker, count, workers)) for worker in range(workers))


def _search(config: B202PilotConfig) -> SearchSummary:
    batches = tuple(
        (config, indices) for indices in _partition_indices(config.candidates, config.workers)
    )
    if config.workers == 1:
        random_values = tuple(value for batch in batches for value in _random_batch(batch))
    else:
        with ThreadPoolExecutor(max_workers=config.workers) as executor:
            random_values = tuple(
                value for batch in executor.map(_random_batch, batches) for value in batch
            )
    starts = tuple(sorted(random_values, key=lambda item: (-item[0], item[1])))[
        : config.local_starts
    ]
    local_payloads = tuple((config, rank, start) for rank, start in enumerate(starts))
    if config.workers == 1:
        local_values = tuple(_local_search(payload) for payload in local_payloads)
    else:
        with ThreadPoolExecutor(max_workers=config.workers) as executor:
            local_values = tuple(executor.map(_local_search, local_payloads))
    ranked = tuple(sorted(enumerate(local_values), key=lambda item: (-item[1][0], item[0])))
    best_rank, best_value = ranked[0]
    best = _oriented_candidate(config, best_rank, best_value)
    found = best.primary.rho >= NEAR_SATURATION_THRESHOLD
    return SearchSummary(
        family=("connected_rank_three_multishell_ladder_with_single_shell_bifurcation_seeds"),
        parallel_backend="deterministic_thread_pool",
        random_candidates=config.candidates,
        local_starts=config.local_starts,
        local_steps_per_start=config.local_steps,
        workers=config.workers,
        best_candidate=best,
        best_rho_objective=best.primary.rho,
        best_b201_square_residual_over_log_rate=(best.b201_tuned_ray.square_residual_over_log_rate),
        near_saturation_threshold=NEAR_SATURATION_THRESHOLD,
        near_saturator_found=found,
        result="near_saturator_found" if found else "bounded_search_no_near_saturator",
    )


def _pinned_b192(root: Path, config: B202PilotConfig) -> tuple[StateObservation, StateObservation]:
    from ns_persistence.experiments import centered_transfer_localization_scout as b192

    path = root / EXPECTED_DEPENDENCIES[1][1]
    report = b192.B192PilotReport.model_validate_json(path.read_text(), strict=True)
    observations: list[StateObservation] = []
    for localization, label in ((1.5, "b192_lambda1.5_N48"), (2.0, "b192_lambda2_N48")):
        operators = SpectralOperators(b192._spectral_config(48, report.config))
        field, _ = b192._ray_optimal_field(operators, localization, report.config.image_radius)
        expected = next(
            row for row in report.rows if row.localization == localization and row.grid_size == 48
        )
        if (
            b192._diagnostics(operators, field, operators.nonlinear_hat(field))
            != expected.diagnostics
        ):
            raise ValueError("B202 failed to reconstruct a pinned B192 state")
        observations.append(_observe(operators, field, "b192", label))
    return observations[0], observations[1]


def _pinned_b196(root: Path) -> tuple[StateObservation, StateObservation]:
    from ns_persistence.experiments import centered_transfer_localization_scout as b192
    from ns_persistence.experiments import centered_transfer_trajectory_scout as b196

    path = root / EXPECTED_DEPENDENCIES[3][1]
    report = b196.B196PilotReport.model_validate_json(path.read_text(), strict=True)
    operators = SpectralOperators(b196._spectral_config(report.config))
    state, _ = b192._ray_optimal_field(operators, report.config.localization, 1)
    initial = _observe(operators, state, "b196", "b196_fine_t0")
    nonlinear = operators.nonlinear_hat(state)
    for _ in range(report.fine.step_count):
        state = b196._etdrk2_step_with_cached_current_nonlinear(
            operators, state, report.fine.step_size, nonlinear
        )
        nonlinear = operators.nonlinear_hat(state)
    final = _observe(operators, state, "b196", "b196_fine_T")
    expected_initial = report.fine.samples[0]
    expected_final = report.fine.samples[-1]
    if (
        initial.primary.enstrophy,
        initial.primary.variance,
        initial.primary.centered_transfer,
    ) != (
        expected_initial.enstrophy,
        expected_initial.centered_variance,
        expected_initial.centered_transfer,
    ):
        raise ValueError("B202 failed to reconstruct the B196 initial state")
    if (
        final.primary.enstrophy,
        final.primary.variance,
        final.primary.centered_transfer,
    ) != (
        expected_final.enstrophy,
        expected_final.centered_variance,
        expected_final.centered_transfer,
    ):
        raise ValueError("B202 failed to reconstruct the B196 final state")
    return initial, final


def _verified_dependencies(
    root: Path,
) -> tuple[
    DependencyArtifact,
    DependencyArtifact,
    DependencyArtifact,
    DependencyArtifact,
    DependencyArtifact,
    DependencyArtifact,
]:
    artifacts: list[DependencyArtifact] = []
    for (role, path), expected_digest in zip(
        EXPECTED_DEPENDENCIES, EXPECTED_DEPENDENCY_HASHES, strict=True
    ):
        artifact = root / path
        if not artifact.is_file():
            raise ValueError(f"B202 dependency missing: {role}")
        observed_digest = _sha256(artifact)
        if observed_digest != expected_digest:
            raise ValueError(f"B202 dependency digest mismatch: {role}")
        artifacts.append(DependencyArtifact(role=role, path=path, sha256=observed_digest))
    return (
        artifacts[0],
        artifacts[1],
        artifacts[2],
        artifacts[3],
        artifacts[4],
        artifacts[5],
    )


def _theorem() -> TheoremLedger:
    return TheoremLedger(
        definitions=("x=D/(2E)_V=Q3/D-x_C=2*(T-x*S)/D_n=N-S*u/(2E)_A_c=(n,L*n)/(D*E)"),
        spectral_direction="w=L^(3/2)u-x*L^(1/2)u",
        exact_norms="norm(w)^2=D*V_norm(L^(1/2)n)^2=D*E*A_c",
        exact_pairing="inner(w,L^(1/2)n)=D*C/2",
        residual_identity=(
            "rho=C^2/(4*E*A_c*V)=cos_angle_squared_and_"
            "min_b_norm(L^(1/2)n-b*w)^2/norm(L^(1/2)n)^2=1-rho"
        ),
        residual_minimizer="b_star=C/(2*V)",
        universal_bound="0<=rho<=1_when_E_A_c_V_are_positive",
        degenerate_extension="if_A_c*V=0_then_C=0_and_rho_is_extended_as_zero",
        equality_centered_form="rho=1_iff_n=b_star*(L-x)*u_in_H1",
        euler_orthogonality="inner(u,N)=0",
        equality_nonlinear_eigenstate=("for_C>0_rho=1_iff_N=beta*(L-E/H)*u_with_beta>0"),
        equality_stretching_corollary=(
            "every_positive_nondegenerate_rho=1_state_has_S=beta*(D-2*E^2/H)>0"
        ),
        zero_stretching_exclusion=(
            "S=0_classes_including_planar_2D_flows_cannot_be_positive_nondegenerate_rho=1_states"
        ),
        vorticity_orthogonality="inner(N,curl(u))=0",
        homochiral_exclusion=(
            "strictly_homochiral_fields_cannot_be_positive_nondegenerate_rho=1_states"
        ),
        degenerate_boundary=(
            "single_shell_Beltrami_and_shear_states_have_V=0_and_lie_outside_the_rho_domain"
        ),
        fixed_shape_scaling=("for_u=a*v_a>0_E=a^2*e_C=a*c_V=V_v_A_c=A_c_v_rho(a*v)=rho(v)"),
        amplitude_optimizer="every_a>0_is_a_rho_maximizer_and_no_unique_amplitude_exists",
        orientation="u_to_minus_u_flips_C_and_preserves_E_V_A_c_rho",
        uniform_gap_hypothesis="rho<=kappa<1_on_every_state_of_an_upward_episode",
        improved_pointwise_bound="C<=2*sqrt(kappa*E*A_c*V)",
        episode_variables="ell=log(q)_Y=nu*integral_V_dt_J=nu^-1*integral_E*A_c_dt",
        episode_inequality="ell+2*Y<=2*sqrt(kappa*Y*J)",
        improved_toll="J>=2*log(q)/kappa",
        b201_tuned_ray=(
            "for_C>0_choose_a=4*nu*V/C_then_log_x_rate=2*nu*V_and_"
            "square_residual_over_log_rate=2*(1-rho)/rho"
        ),
        exact_eigenstate_consequence=(
            "a_positive_nondegenerate_exact_eigenstate_can_be_scaled_to_beta=2*nu_"
            "and_then_has_zero_B201_square_residual_and_positive_log_x_rate"
        ),
        exact_eigenstate_consequence_is_conditional=True,
        theorem_scope="conditional_uniform_instantaneous_gap_implication_only",
    )


def run_b202_pilot(root: Path, config: B202PilotConfig | None = None) -> B202PilotReport:
    config = B202PilotConfig() if config is None else config
    dependencies = _verified_dependencies(root)
    b192_observations = _pinned_b192(root, config)
    b196_observations = _pinned_b196(root)
    return B202PilotReport(
        schema_version="b202-instantaneous-residual-gap-scout-v1",
        config=config,
        dependencies=dependencies,
        theorem=_theorem(),
        pinned_observations=(
            b192_observations[0],
            b192_observations[1],
            b196_observations[0],
            b196_observations[1],
        ),
        search=_search(config),
        truth=TruthBoundary(
            exact_rho_bound_proved=True,
            conditional_improved_toll_proved=True,
            amplitude_invariance_proved=True,
            numerical_reconnaissance_only_for_uniform_gap=True,
            finite_search_exhaustive_only_for_declared_candidates_and_optimizer=True,
            exact_positive_nondegenerate_eigenstate_certified=False,
            positive_episode_residual_gap_refuted=False,
            uniform_kappa_below_one_proved=False,
            trajectory_history_bound_proved=False,
            all_data_continuation_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run B202 instantaneous residual-gap scout.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    arguments = parser.parse_args()
    report = run_b202_pilot(
        arguments.root,
        B202PilotConfig(workers=arguments.workers),
    )
    serialized = report.model_dump_json(indent=2) + "\n"
    if arguments.output is None:
        sys.stdout.write(serialized)
    else:
        arguments.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
