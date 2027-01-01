from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from enum import StrEnum
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, ValidationInfo, model_validator

from ns_persistence.experiments.tangential_stationarity import (
    _log_theta_gradient,
    _normalized_parameters,
    _ray_invariants,
    _translation_tangents,
    parameters_from_velocity,
    representative_cube_support,
    velocity_from_parameters,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import ModeNetworkParameters, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.triads import normalized_heterochiral_triad_hat
from ns_persistence.types import (
    ActiveBandwidth,
    ExitCode,
    FourierMode,
    FourierSupport,
    FourierVelocityField,
    GridSchedule,
    GridSize,
    HelicitySign,
    RandomSeed,
)

type ParameterVector = npt.NDArray[np.float64]
type StartPayload = tuple[BandwidthOneCampaignConfig, BandwidthOneStart]

FiniteScalar = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite bandwidth-one experiment value"),
]
PositiveScalar = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive bandwidth-one experiment value"),
]
NonnegativeScalar = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Non-negative experiment residual"),
]
PositiveCount = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Positive campaign count"),
]
NonnegativeCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Non-negative campaign count"),
]
CoordinateComponent = Annotated[
    int,
    Strict(),
    Field(ge=0, le=3, description="Real transverse coordinate within a representative mode"),
]
EvidenceTier = Literal["E1"]
ScopeLabel = Literal["numerical_no_proof"]
ResidualMetric = Literal["complete_quotient_dual_enstrophy_l2"]
CoordinateRegion = Literal["inner", "outer"]
ExecutionTrustLabel = Literal["unauthenticated_requested_execution_metadata"]

ACTIVE_BANDWIDTH: ActiveBandwidth = 1
COMPLETE_GRADIENT_BANDWIDTH: ActiveBandwidth = 2
ACTIVE_REPRESENTATIVE_SUPPORT = representative_cube_support(ACTIVE_BANDWIDTH)
COMPLETE_REPRESENTATIVE_SUPPORT = representative_cube_support(COMPLETE_GRADIENT_BANDWIDTH)
PARAMETERS_PER_MODE = 4
ACTIVE_PARAMETER_COUNT = PARAMETERS_PER_MODE * len(ACTIVE_REPRESENTATIVE_SUPPORT)
COMPLETE_PARAMETER_COUNT = PARAMETERS_PER_MODE * len(COMPLETE_REPRESENTATIVE_SUPPORT)
KNOWN_START_COUNT = 2
REQUIRED_REFINEMENT_GRIDS: tuple[GridSize, ...] = (14, 26, 38)
DEFAULT_SEED = 22051
DEFAULT_RANDOM_STARTS = 1
DEFAULT_ITERATIONS = 2
DEFAULT_WORKERS = 1
DEFAULT_VISCOSITY = 0.01
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_GRADIENT_TOLERANCE = 1.0e-8
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-12
DEFAULT_RELATIVE_TOLERANCE = 1.0e-12
INITIAL_LINE_SEARCH_STEP = 0.25
MINIMUM_LINE_SEARCH_STEP = 1.0e-12
ARMIJO_FRACTION = 1.0e-4
MACHINE_SCALE_TOLERANCE = 64.0 * np.finfo(np.float64).eps
EVIDENCE_RELATIVE_TOLERANCE = 1.0e-10
EVIDENCE_ABSOLUTE_TOLERANCE = 1.0e-12
SHAPE_INVARIANT_TOLERANCE = 1.0e-11
E1_EVIDENCE_TIER: EvidenceTier = "E1"
NO_PROOF_SCOPE: ScopeLabel = "numerical_no_proof"
COMPLETE_RESIDUAL_METRIC: ResidualMetric = "complete_quotient_dual_enstrophy_l2"
UNAUTHENTICATED_EXECUTION_TRUST_LABEL: ExecutionTrustLabel = (
    "unauthenticated_requested_execution_metadata"
)
BULK_REPLAY_WARNING = (
    "Persisted bulk JSON validation is intentionally sequential and is estimated at "
    "approximately 79 minutes for 128 total starts and 240 iterations on the benchmark host."
)

FullBandwidthParameterSchedule = Annotated[
    tuple[FiniteScalar, ...],
    Field(
        min_length=ACTIVE_PARAMETER_COUNT,
        max_length=ACTIVE_PARAMETER_COUNT,
        description="Fifty-two real transverse coefficients on the full bandwidth-one cube",
    ),
]
TranslationWardDefects = Annotated[
    tuple[FiniteScalar, FiniteScalar, FiniteScalar],
    Field(description="Raw translation Ward defects along the three coordinate axes"),
]


class BandwidthOneStartKind(StrEnum):
    RANDOM = "random"
    HETEROCHIRAL_TRIAD = "known_heterochiral_triad"
    RANK_THREE_NETWORK = "known_rank_three_network"


class CampaignTermination(StrEnum):
    RESTRICTED_TOLERANCE = "restricted_tolerance"
    ITERATION_BUDGET = "iteration_budget"
    LINE_SEARCH_FAILURE = "line_search_failure"


class _CampaignModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class BandwidthOneCampaignConfig(_CampaignModel):
    seed: RandomSeed = DEFAULT_SEED
    random_starts: PositiveCount = DEFAULT_RANDOM_STARTS
    iterations: PositiveCount = DEFAULT_ITERATIONS
    grid_size: GridSize = REQUIRED_REFINEMENT_GRIDS[0]
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    gradient_tolerance: PositiveScalar = DEFAULT_GRADIENT_TOLERANCE
    active_bandwidth: Literal[1] = 1
    refinement_grid_sizes: GridSchedule = REQUIRED_REFINEMENT_GRIDS

    @model_validator(mode="after")
    def support_and_refinement_contract_is_complete(self: Self) -> Self:
        if self.grid_size != REQUIRED_REFINEMENT_GRIDS[0]:
            raise ValueError("the bandwidth-one campaign search grid must be 14")
        if self.refinement_grid_sizes != REQUIRED_REFINEMENT_GRIDS:
            raise ValueError("the refinement grid schedule must be exactly 14, 26, 38")
        if any(
            grid_size <= 6 * COMPLETE_GRADIENT_BANDWIDTH for grid_size in self.refinement_grid_sizes
        ):
            raise ValueError("every grid must satisfy N > 6 * complete gradient bandwidth")
        return self


class BandwidthOneExecutionMetadata(_CampaignModel):
    requested_workers: PositiveCount = DEFAULT_WORKERS
    trust_label: ExecutionTrustLabel = UNAUTHENTICATED_EXECUTION_TRUST_LABEL


DEFAULT_EXECUTION_METADATA = BandwidthOneExecutionMetadata()


class BandwidthOneStart(_CampaignModel):
    start_index: NonnegativeCount
    kind: BandwidthOneStartKind
    random_seed: RandomSeed | None = None

    @model_validator(mode="after")
    def random_seed_matches_start_kind(self: Self) -> Self:
        if self.kind is BandwidthOneStartKind.RANDOM and self.random_seed is None:
            raise ValueError("a random start must retain its deterministic seed")
        if self.kind is not BandwidthOneStartKind.RANDOM and self.random_seed is not None:
            raise ValueError("an embedded known start must not claim a random seed")
        return self


class WardDefects(_CampaignModel):
    amplitude: FiniteScalar
    translations: TranslationWardDefects
    maximum_absolute: NonnegativeScalar

    @model_validator(mode="after")
    def maximum_matches_raw_defects(self: Self) -> Self:
        expected = max(abs(self.amplitude), *(abs(value) for value in self.translations))
        if not _numerically_equal(self.maximum_absolute, expected):
            raise ValueError("maximum Ward defect does not match the raw gauge actions")
        return self


class WeightedMaximumCoordinate(_CampaignModel):
    mode: FourierMode
    component: CoordinateComponent
    region: CoordinateRegion
    signed_value: FiniteScalar
    absolute_value: NonnegativeScalar

    @model_validator(mode="after")
    def absolute_value_matches_signed_value(self: Self) -> Self:
        if not _numerically_equal(self.absolute_value, abs(self.signed_value)):
            raise ValueError("weighted coordinate magnitude does not match its signed value")
        return self


class ShapeInvariantEvidence(_CampaignModel):
    kinetic_energy: PositiveScalar
    kinetic_energy_absolute_error: NonnegativeScalar
    divergence_maximum_absolute: NonnegativeScalar
    hermitian_maximum_absolute_error: NonnegativeScalar
    mean_mode_maximum_absolute: NonnegativeScalar

    @model_validator(mode="after")
    def normalization_and_structure_are_consistent(self: Self) -> Self:
        if not _numerically_equal(
            self.kinetic_energy_absolute_error,
            abs(self.kinetic_energy - 1.0),
        ):
            raise ValueError("kinetic-energy error does not match the stored energy")
        if (
            max(
                self.kinetic_energy_absolute_error,
                self.divergence_maximum_absolute,
                self.hermitian_maximum_absolute_error,
                self.mean_mode_maximum_absolute,
            )
            > SHAPE_INVARIANT_TOLERANCE
        ):
            raise ValueError("shape normalization or Fourier structure exceeds tolerance")
        return self


class CompleteGradientResiduals(_CampaignModel):
    shape_invariants: ShapeInvariantEvidence
    ward_defects: WardDefects
    restricted_quotient_residual: NonnegativeScalar
    complete_raw_dual_enstrophy_residual: NonnegativeScalar
    complete_quotient_dual_enstrophy_residual: NonnegativeScalar
    raw_inner_residual: NonnegativeScalar
    raw_outer_residual: NonnegativeScalar
    quotient_inner_residual: NonnegativeScalar
    quotient_outer_residual: NonnegativeScalar
    weighted_maximum_coordinate: WeightedMaximumCoordinate
    active_mode_count: PositiveCount
    active_coordinate_count: PositiveCount
    complete_mode_count: PositiveCount
    complete_coordinate_count: PositiveCount

    @model_validator(mode="after")
    def residual_decomposition_and_counts_are_consistent(self: Self) -> Self:
        if (
            self.active_mode_count,
            self.active_coordinate_count,
            self.complete_mode_count,
            self.complete_coordinate_count,
        ) != (
            len(ACTIVE_REPRESENTATIVE_SUPPORT),
            ACTIVE_PARAMETER_COUNT,
            len(COMPLETE_REPRESENTATIVE_SUPPORT),
            COMPLETE_PARAMETER_COUNT,
        ):
            raise ValueError("stored mode and coordinate counts do not match B=1 and B=2")
        expected_raw = math.hypot(self.raw_inner_residual, self.raw_outer_residual)
        expected_quotient = math.hypot(
            self.quotient_inner_residual,
            self.quotient_outer_residual,
        )
        if not _numerically_equal(self.complete_raw_dual_enstrophy_residual, expected_raw):
            raise ValueError("complete raw residual does not match its inner/outer split")
        if not _numerically_equal(
            self.complete_quotient_dual_enstrophy_residual,
            expected_quotient,
        ):
            raise ValueError("complete quotient residual does not match its inner/outer split")
        if not _numerically_equal(
            self.restricted_quotient_residual,
            self.quotient_inner_residual,
        ):
            raise ValueError("restricted quotient residual must equal the complete inner residual")
        if (
            self.weighted_maximum_coordinate.absolute_value
            > self.complete_quotient_dual_enstrophy_residual + EVIDENCE_ABSOLUTE_TOLERANCE
        ):
            raise ValueError("weighted maximum coordinate exceeds the complete quotient norm")
        return self


class BandwidthOneCandidate(_CampaignModel):
    start: BandwidthOneStart
    iterations: NonnegativeCount
    termination_reason: CampaignTermination
    parameters: FullBandwidthParameterSchedule
    log_theta_maximum: FiniteScalar
    residuals: CompleteGradientResiduals

    @model_validator(mode="after")
    def normalized_parameters_match_termination(self: Self) -> Self:
        parameters = np.asarray(self.parameters, dtype=np.float64)
        if not _numerically_equal(float(np.dot(parameters, parameters)), 1.0):
            raise ValueError("candidate parameters must have unit Euclidean norm")
        return self


class BandwidthOneResolutionEvidence(_CampaignModel):
    grid_size: GridSize
    log_theta_maximum: FiniteScalar
    residuals: CompleteGradientResiduals


class BandwidthOneCampaignReport(_CampaignModel):
    config: BandwidthOneCampaignConfig
    execution_metadata: BandwidthOneExecutionMetadata
    evidence_tier: EvidenceTier = E1_EVIDENCE_TIER
    scope_label: ScopeLabel = NO_PROOF_SCOPE
    residual_metric: ResidualMetric = COMPLETE_RESIDUAL_METRIC
    active_support: FourierSupport
    complete_support: FourierSupport
    known_starts: PositiveCount
    random_starts: PositiveCount
    total_starts: PositiveCount
    endpoints: tuple[BandwidthOneCandidate, ...]
    best: BandwidthOneCandidate
    refinements: tuple[BandwidthOneResolutionEvidence, ...]

    @model_validator(mode="after")
    def persisted_campaign_replays(self: Self, info: ValidationInfo) -> Self:
        _validate_campaign_report_structure(self)
        if isinstance(info.context, _TrustedCampaignReplay):
            expected_candidates = info.context.endpoints
            expected_refinements = info.context.refinements
        else:
            expected_candidates = _search_candidates(self.config, requested_workers=1)
            expected_best = _best_candidate(expected_candidates)
            expected_refinements = tuple(
                _resolution_evidence(
                    self.config,
                    grid_size,
                    np.asarray(expected_best.parameters, dtype=np.float64),
                )
                for grid_size in self.config.refinement_grid_sizes
            )
        _validate_campaign_report_replay(self, expected_candidates, expected_refinements)
        return self


class _TrustedCampaignReplay(_CampaignModel):
    endpoints: tuple[BandwidthOneCandidate, ...]
    refinements: tuple[BandwidthOneResolutionEvidence, ...]


def _numerically_equal(left: float, right: float) -> bool:
    return math.isclose(
        left,
        right,
        rel_tol=EVIDENCE_RELATIVE_TOLERANCE,
        abs_tol=EVIDENCE_ABSOLUTE_TOLERANCE,
    )


def _spectral_config(
    config: BandwidthOneCampaignConfig,
    grid_size: GridSize,
) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=grid_size,
        viscosity=config.viscosity,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=COMPLETE_GRADIENT_BANDWIDTH,
        absolute_tolerance=DEFAULT_ABSOLUTE_TOLERANCE,
        relative_tolerance=DEFAULT_RELATIVE_TOLERANCE,
    )


def _enstrophy_coordinate_weights(
    operators: SpectralOperators,
    support: FourierSupport,
) -> ParameterVector:
    fundamental_wave_number = 2.0 * math.pi / operators.config.side_length
    return np.repeat(
        np.asarray(
            [
                fundamental_wave_number
                * math.sqrt(2.0 * sum(component * component for component in mode))
                for mode in support
            ],
            dtype=np.float64,
        ),
        PARAMETERS_PER_MODE,
    )


def _horizontal_dual_coordinates(
    operators: SpectralOperators,
    support: FourierSupport,
    parameters: ParameterVector,
    gradient: ParameterVector,
) -> ParameterVector:
    weights = _enstrophy_coordinate_weights(operators, support)
    projected = np.asarray(gradient / weights, dtype=np.float64)
    orthonormal_gauges: list[ParameterVector] = []
    for gauge in (parameters, *_translation_tangents(support, parameters)):
        candidate = np.asarray(weights * gauge, dtype=np.float64)
        for previous in orthonormal_gauges:
            candidate -= float(np.dot(candidate, previous)) * previous
        norm = float(np.linalg.norm(candidate))
        if norm > MACHINE_SCALE_TOLERANCE:
            orthonormal_gauges.append(candidate / norm)
    for gauge in orthonormal_gauges:
        projected -= float(np.dot(projected, gauge)) * gauge
    return projected


def _ward_defects(
    operators: SpectralOperators,
    support: FourierSupport,
    parameters: ParameterVector,
    gradient: ParameterVector,
) -> WardDefects:
    amplitude = float(np.dot(gradient, parameters))
    translation_tangents = _translation_tangents(support, parameters)
    fundamental_wave_number = 2.0 * math.pi / operators.config.side_length
    translations: TranslationWardDefects = (
        fundamental_wave_number * float(np.dot(gradient, translation_tangents[0])),
        fundamental_wave_number * float(np.dot(gradient, translation_tangents[1])),
        fundamental_wave_number * float(np.dot(gradient, translation_tangents[2])),
    )
    return WardDefects(
        amplitude=amplitude,
        translations=translations,
        maximum_absolute=max(abs(amplitude), *(abs(value) for value in translations)),
    )


def _inner_coordinate_mask() -> npt.NDArray[np.bool_]:
    active_modes = frozenset(ACTIVE_REPRESENTATIVE_SUPPORT)
    return np.repeat(
        np.asarray(
            [mode in active_modes for mode in COMPLETE_REPRESENTATIVE_SUPPORT],
            dtype=np.bool_,
        ),
        PARAMETERS_PER_MODE,
    )


def _weighted_maximum_coordinate(
    quotient_dual_coordinates: ParameterVector,
) -> WeightedMaximumCoordinate:
    coordinate_index = int(np.argmax(np.abs(quotient_dual_coordinates)))
    mode_index, component = divmod(coordinate_index, PARAMETERS_PER_MODE)
    mode = COMPLETE_REPRESENTATIVE_SUPPORT[mode_index]
    signed_value = float(quotient_dual_coordinates[coordinate_index])
    return WeightedMaximumCoordinate(
        mode=mode,
        component=component,
        region="inner" if mode in ACTIVE_REPRESENTATIVE_SUPPORT else "outer",
        signed_value=signed_value,
        absolute_value=abs(signed_value),
    )


def _shape_invariant_evidence(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> ShapeInvariantEvidence:
    kinetic_energy = 0.5 * operators.energy_inner_product(velocity_hat, velocity_hat)
    divergence = np.sum(operators.wave_numbers * velocity_hat, axis=0)
    negative_indices = (-np.arange(operators.grid_size, dtype=np.int64)) % operators.grid_size
    conjugate_partner = np.conjugate(
        np.take(
            np.take(
                np.take(velocity_hat, negative_indices, axis=1),
                negative_indices,
                axis=2,
            ),
            negative_indices,
            axis=3,
        )
    )
    return ShapeInvariantEvidence(
        kinetic_energy=float(kinetic_energy),
        kinetic_energy_absolute_error=abs(float(kinetic_energy) - 1.0),
        divergence_maximum_absolute=float(np.max(np.abs(divergence))),
        hermitian_maximum_absolute_error=float(np.max(np.abs(velocity_hat - conjugate_partner))),
        mean_mode_maximum_absolute=float(np.max(np.abs(velocity_hat[:, 0, 0, 0]))),
    )


def _complete_residuals(
    operators: SpectralOperators,
    parameters: ParameterVector,
) -> CompleteGradientResiduals:
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    active_parameters = parameters_from_velocity(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    complete_parameters = parameters_from_velocity(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    restricted_gradient = _log_theta_gradient(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    complete_gradient = _log_theta_gradient(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    ward_defects = _ward_defects(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        complete_parameters,
        complete_gradient,
    )
    restricted_quotient = _horizontal_dual_coordinates(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        active_parameters,
        restricted_gradient,
    )
    weights = _enstrophy_coordinate_weights(operators, COMPLETE_REPRESENTATIVE_SUPPORT)
    raw_dual = np.asarray(complete_gradient / weights, dtype=np.float64)
    quotient_dual = _horizontal_dual_coordinates(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        complete_parameters,
        complete_gradient,
    )
    inner = _inner_coordinate_mask()
    outer = np.logical_not(inner)
    raw_inner = float(np.linalg.norm(raw_dual[inner]))
    raw_outer = float(np.linalg.norm(raw_dual[outer]))
    quotient_inner = float(np.linalg.norm(quotient_dual[inner]))
    quotient_outer = float(np.linalg.norm(quotient_dual[outer]))
    return CompleteGradientResiduals(
        shape_invariants=_shape_invariant_evidence(operators, velocity_hat),
        ward_defects=ward_defects,
        restricted_quotient_residual=float(np.linalg.norm(restricted_quotient)),
        complete_raw_dual_enstrophy_residual=math.hypot(raw_inner, raw_outer),
        complete_quotient_dual_enstrophy_residual=math.hypot(
            quotient_inner,
            quotient_outer,
        ),
        raw_inner_residual=raw_inner,
        raw_outer_residual=raw_outer,
        quotient_inner_residual=quotient_inner,
        quotient_outer_residual=quotient_outer,
        weighted_maximum_coordinate=_weighted_maximum_coordinate(quotient_dual),
        active_mode_count=len(ACTIVE_REPRESENTATIVE_SUPPORT),
        active_coordinate_count=ACTIVE_PARAMETER_COUNT,
        complete_mode_count=len(COMPLETE_REPRESENTATIVE_SUPPORT),
        complete_coordinate_count=COMPLETE_PARAMETER_COUNT,
    )


def _positive_orientation(
    operators: SpectralOperators,
    parameters: ParameterVector,
) -> ParameterVector:
    normalized = _normalized_parameters(parameters)
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        normalized,
    )
    invariants = _ray_invariants(operators, velocity_hat)
    if invariants.stretching_cubic < 0.0:
        return np.asarray(-normalized, dtype=np.float64)
    return normalized


def _known_seed_parameters(
    config: BandwidthOneCampaignConfig,
    kind: BandwidthOneStartKind,
) -> ParameterVector:
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    family_config = operators.config.model_copy(update={"active_bandwidth": ACTIVE_BANDWIDTH})
    if kind is BandwidthOneStartKind.HETEROCHIRAL_TRIAD:
        velocity_hat = normalized_heterochiral_triad_hat(family_config)
    elif kind is BandwidthOneStartKind.RANK_THREE_NETWORK:
        family = minimal_connected_rank_three_family(
            family_config,
            ModeNetworkParameters(
                genuinely_3d_energy_fraction=0.05,
                new_mode_energy_share=0.8,
                relative_phase_radians=math.pi / 2.0,
                vertical_helicity=HelicitySign.NEGATIVE,
                oblique_helicity=HelicitySign.POSITIVE,
            ),
        )
        velocity_hat = normalized_mode_network_hat(family)
    else:
        raise ValueError("random starts do not have embedded known coefficients")
    return _positive_orientation(
        operators,
        parameters_from_velocity(
            operators,
            ACTIVE_REPRESENTATIVE_SUPPORT,
            velocity_hat,
        ),
    )


def _initial_parameters(
    config: BandwidthOneCampaignConfig,
    start: BandwidthOneStart,
) -> ParameterVector:
    if start.kind is not BandwidthOneStartKind.RANDOM:
        return _known_seed_parameters(config, start.kind)
    if start.random_seed is None:
        raise ValueError("random start seed is missing")
    parameters = np.random.default_rng(start.random_seed).standard_normal(ACTIVE_PARAMETER_COUNT)
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    return _positive_orientation(operators, parameters)


def _restricted_ascent_state(
    operators: SpectralOperators,
    parameters: ParameterVector,
) -> tuple[FiniteScalar, NonnegativeScalar, ParameterVector]:
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    invariants = _ray_invariants(operators, velocity_hat)
    gradient = _log_theta_gradient(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    quotient_dual = _horizontal_dual_coordinates(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
        gradient,
    )
    weights = _enstrophy_coordinate_weights(operators, ACTIVE_REPRESENTATIVE_SUPPORT)
    direction = np.asarray(quotient_dual / weights, dtype=np.float64)
    return (
        invariants.log_theta_maximum,
        float(np.linalg.norm(quotient_dual)),
        direction,
    )


def _candidate_from_parameters(
    config: BandwidthOneCampaignConfig,
    start: BandwidthOneStart,
    iterations: NonnegativeCount,
    termination_reason: CampaignTermination,
    parameters: ParameterVector,
) -> BandwidthOneCandidate:
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    oriented = _positive_orientation(operators, parameters)
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        oriented,
    )
    invariants = _ray_invariants(operators, velocity_hat)
    return BandwidthOneCandidate(
        start=start,
        iterations=iterations,
        termination_reason=termination_reason,
        parameters=tuple(float(value) for value in oriented),
        log_theta_maximum=invariants.log_theta_maximum,
        residuals=_complete_residuals(operators, oriented),
    )


def _optimize_start(payload: StartPayload) -> BandwidthOneCandidate:
    config, start = payload
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    parameters = _initial_parameters(config, start)
    objective, residual, direction = _restricted_ascent_state(operators, parameters)
    for iteration in range(config.iterations):
        if residual <= config.gradient_tolerance:
            return _candidate_from_parameters(
                config,
                start,
                iteration,
                CampaignTermination.RESTRICTED_TOLERANCE,
                parameters,
            )
        slope = residual**2
        step = INITIAL_LINE_SEARCH_STEP
        accepted = False
        while step >= MINIMUM_LINE_SEARCH_STEP:
            candidate_parameters = _normalized_parameters(parameters + step * direction)
            candidate_hat = velocity_from_parameters(
                operators,
                ACTIVE_REPRESENTATIVE_SUPPORT,
                candidate_parameters,
            )
            candidate_objective = _ray_invariants(
                operators,
                candidate_hat,
            ).log_theta_maximum
            if candidate_objective >= objective + ARMIJO_FRACTION * step * slope:
                accepted = True
                break
            step *= 0.5
        if not accepted:
            return _candidate_from_parameters(
                config,
                start,
                iteration,
                CampaignTermination.LINE_SEARCH_FAILURE,
                parameters,
            )
        parameters = candidate_parameters
        objective, residual, direction = _restricted_ascent_state(operators, parameters)
    termination = (
        CampaignTermination.RESTRICTED_TOLERANCE
        if residual <= config.gradient_tolerance
        else CampaignTermination.ITERATION_BUDGET
    )
    return _candidate_from_parameters(
        config,
        start,
        config.iterations,
        termination,
        parameters,
    )


def _start_schedule(config: BandwidthOneCampaignConfig) -> tuple[BandwidthOneStart, ...]:
    random_starts = tuple(
        BandwidthOneStart(
            start_index=start_index,
            kind=BandwidthOneStartKind.RANDOM,
            random_seed=config.seed + start_index,
        )
        for start_index in range(config.random_starts)
    )
    return (
        *random_starts,
        BandwidthOneStart(
            start_index=config.random_starts,
            kind=BandwidthOneStartKind.HETEROCHIRAL_TRIAD,
            random_seed=None,
        ),
        BandwidthOneStart(
            start_index=config.random_starts + 1,
            kind=BandwidthOneStartKind.RANK_THREE_NETWORK,
            random_seed=None,
        ),
    )


def _search_candidates(
    config: BandwidthOneCampaignConfig,
    requested_workers: PositiveCount,
) -> tuple[BandwidthOneCandidate, ...]:
    payloads = tuple((config, start) for start in _start_schedule(config))
    if requested_workers == 1:
        return tuple(_optimize_start(payload) for payload in payloads)
    with ProcessPoolExecutor(max_workers=requested_workers) as executor:
        return tuple(executor.map(_optimize_start, payloads))


def _resolution_evidence(
    config: BandwidthOneCampaignConfig,
    grid_size: GridSize,
    parameters: ParameterVector,
) -> BandwidthOneResolutionEvidence:
    operators = SpectralOperators(_spectral_config(config, grid_size))
    oriented = _positive_orientation(operators, parameters)
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        oriented,
    )
    return BandwidthOneResolutionEvidence(
        grid_size=grid_size,
        log_theta_maximum=_ray_invariants(operators, velocity_hat).log_theta_maximum,
        residuals=_complete_residuals(operators, oriented),
    )


def _best_candidate(
    candidates: tuple[BandwidthOneCandidate, ...],
) -> BandwidthOneCandidate:
    return min(
        candidates,
        key=lambda candidate: (
            candidate.residuals.complete_quotient_dual_enstrophy_residual,
            candidate.start.start_index,
        ),
    )


def _validate_campaign_report_structure(report: BandwidthOneCampaignReport) -> None:
    if (
        report.evidence_tier,
        report.scope_label,
        report.residual_metric,
        report.execution_metadata.trust_label,
    ) != (
        E1_EVIDENCE_TIER,
        NO_PROOF_SCOPE,
        COMPLETE_RESIDUAL_METRIC,
        UNAUTHENTICATED_EXECUTION_TRUST_LABEL,
    ):
        raise ValueError("report evidence and execution metadata labels must remain explicit")
    if report.active_support != ACTIVE_REPRESENTATIVE_SUPPORT:
        raise ValueError("report must retain the complete bandwidth-one representative support")
    if report.complete_support != COMPLETE_REPRESENTATIVE_SUPPORT:
        raise ValueError("report must retain the complete bandwidth-two gradient support")
    if report.known_starts != KNOWN_START_COUNT:
        raise ValueError("report must retain both embedded known starts")
    if report.random_starts != report.config.random_starts:
        raise ValueError("report random start count must match its config")
    if report.total_starts != report.random_starts + report.known_starts:
        raise ValueError("report total must equal random plus embedded known starts")
    if len(report.endpoints) != report.total_starts:
        raise ValueError("report must retain exactly one endpoint per configured start")
    if tuple(candidate.start for candidate in report.endpoints) != _start_schedule(report.config):
        raise ValueError("report endpoints must follow the configured start schedule")
    if report.best != _best_candidate(report.endpoints):
        raise ValueError("best endpoint must minimize the stored complete quotient residual")
    if tuple(refinement.grid_size for refinement in report.refinements) != (
        report.config.refinement_grid_sizes
    ):
        raise ValueError("report refinement schedule must match its scientific config")


def _validate_campaign_report_replay(
    report: BandwidthOneCampaignReport,
    expected_candidates: tuple[BandwidthOneCandidate, ...],
    expected_refinements: tuple[BandwidthOneResolutionEvidence, ...],
) -> None:
    if report.endpoints != expected_candidates:
        raise ValueError("campaign endpoints do not replay from the deterministic starts")
    expected_best = _best_candidate(expected_candidates)
    if report.best != expected_best:
        raise ValueError("best endpoint must minimize the complete quotient residual")
    if report.refinements != expected_refinements:
        raise ValueError("refinement evidence does not replay from the selected endpoint")


def run_bandwidth_one_campaign(
    config: BandwidthOneCampaignConfig,
    execution_metadata: BandwidthOneExecutionMetadata = DEFAULT_EXECUTION_METADATA,
) -> BandwidthOneCampaignReport:
    candidates = _search_candidates(config, execution_metadata.requested_workers)
    best = _best_candidate(candidates)
    parameters = np.asarray(best.parameters, dtype=np.float64)
    refinements = tuple(
        _resolution_evidence(config, grid_size, parameters)
        for grid_size in config.refinement_grid_sizes
    )
    unvalidated_report = BandwidthOneCampaignReport.model_construct(
        config=config,
        execution_metadata=execution_metadata,
        active_support=ACTIVE_REPRESENTATIVE_SUPPORT,
        complete_support=COMPLETE_REPRESENTATIVE_SUPPORT,
        known_starts=KNOWN_START_COUNT,
        random_starts=config.random_starts,
        total_starts=config.random_starts + KNOWN_START_COUNT,
        endpoints=candidates,
        best=best,
        refinements=refinements,
    )
    return BandwidthOneCampaignReport.model_validate(
        unvalidated_report,
        context=_TrustedCampaignReplay(
            endpoints=candidates,
            refinements=refinements,
        ),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run an E1 bandwidth-one complete-gradient stationarity campaign.",
        epilog=BULK_REPLAY_WARNING,
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--random-starts", type=int, default=DEFAULT_RANDOM_STARTS)
    parser.add_argument("--iterations", type=int, default=DEFAULT_ITERATIONS)
    parser.add_argument(
        "--workers",
        dest="requested_workers",
        type=int,
        default=DEFAULT_WORKERS,
    )
    parser.add_argument(
        "--gradient-tolerance",
        type=float,
        default=DEFAULT_GRADIENT_TOLERANCE,
    )
    return parser


def main(argv: Sequence[str] | None = None) -> ExitCode:
    namespace = _argument_parser().parse_args(argv)
    config = BandwidthOneCampaignConfig.model_validate(namespace, from_attributes=True)
    execution_metadata = BandwidthOneExecutionMetadata(
        requested_workers=namespace.requested_workers
    )
    report = run_bandwidth_one_campaign(config, execution_metadata)
    sys.stdout.write(report.model_dump_json(indent=2))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
