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
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    Strict,
    ValidationInfo,
    model_validator,
    validate_call,
)

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import ModeNetworkParameters, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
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
FiniteScalar = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite numerical experiment value"),
]
PositiveScalar = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Strictly positive experiment value"),
]
NonnegativeScalar = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Non-negative experiment value"),
]
UnitFraction = Annotated[
    float,
    Strict(),
    Field(ge=0.0, le=1.0, allow_inf_nan=False, description="Fraction of unit kinetic energy"),
]
PositiveCount = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Positive experiment item count"),
]
NonnegativeCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Non-negative experiment item count"),
]
EXPECTED_FAMILY_PARAMETER_COUNT = 20
FamilyConvergedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether the family residual met the configured tolerance"),
]
FamilyParameterSchedule = Annotated[
    tuple[FiniteScalar, ...],
    Field(
        min_length=EXPECTED_FAMILY_PARAMETER_COUNT,
        max_length=EXPECTED_FAMILY_PARAMETER_COUNT,
        description="Twenty real coefficients for the five representative Fourier modes",
    ),
]
EvidenceLevel = Literal["E1"]
ScopeLabel = Literal["numerical_reconnaissance_no_proof"]
ResidualMetricLabel = Literal["gauge_projected_parameter_l2_of_log_theta_gradient"]

MINIMAL_REPRESENTATIVE_SUPPORT: FourierSupport = (
    (0, 0, 1),
    (0, 1, 0),
    (1, 0, 0),
    (1, 0, 1),
    (1, 1, 0),
)
DEFAULT_GRID_SIZES: tuple[GridSize, ...] = (14, 26, 38)
PARAMETERS_PER_MODE = 4
DEFAULT_VISCOSITY = 0.01
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_SEED = 19033
DEFAULT_STARTS = 12
DEFAULT_ITERATIONS = 240
DEFAULT_WORKERS = 4
DEFAULT_GRADIENT_TOLERANCE = 1.0e-9
DEFAULT_FINITE_DIFFERENCE_STEP = 1.0e-6
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-12
DEFAULT_RELATIVE_TOLERANCE = 1.0e-12
PUBLISHED_CUBIC_CONSTANT = 27.0 / (8.0 * math.pi**4)
ARMIJO_FRACTION = 1.0e-4
MINIMUM_LINE_SEARCH_STEP = 1.0e-12
INITIAL_LINE_SEARCH_STEP = 0.25
EVIDENCE_RELATIVE_TOLERANCE = 1.0e-10
EVIDENCE_ABSOLUTE_TOLERANCE = 1.0e-12
MACHINE_SCALE_TOLERANCE = 64.0 * np.finfo(np.float64).eps
FULL_GRADIENT_BANDWIDTH: ActiveBandwidth = 2
EXPECTED_FULL_REPRESENTATIVE_MODE_COUNT = 62
EXPECTED_FULL_COORDINATE_COUNT = 248
EXPECTED_FINITE_DIFFERENCE_COORDINATE_COUNT = 16
E1_EVIDENCE_LEVEL: EvidenceLevel = "E1"
NO_PROOF_SCOPE: ScopeLabel = "numerical_reconnaissance_no_proof"
RESIDUAL_METRIC: ResidualMetricLabel = "gauge_projected_parameter_l2_of_log_theta_gradient"
PUBLIC_VALIDATION_CONFIG = ConfigDict(strict=True, arbitrary_types_allowed=True)


class SearchTermination(StrEnum):
    FAMILY_TOLERANCE = "family_tolerance"
    ITERATION_BUDGET = "iteration_budget"
    LINE_SEARCH_FAILURE = "line_search_failure"


def _numerically_equal(left: float, right: float) -> bool:
    return math.isclose(
        left,
        right,
        rel_tol=EVIDENCE_RELATIVE_TOLERANCE,
        abs_tol=EVIDENCE_ABSOLUTE_TOLERANCE,
    )


def _positively_relatively_equal(left: float, right: float) -> bool:
    return math.isclose(
        left,
        right,
        rel_tol=EVIDENCE_RELATIVE_TOLERANCE,
        abs_tol=0.0,
    )


class _ExperimentModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ThetaSearchConfig(_ExperimentModel):
    seed: RandomSeed = DEFAULT_SEED
    starts: PositiveCount = DEFAULT_STARTS
    iterations: PositiveCount = DEFAULT_ITERATIONS
    workers: PositiveCount = DEFAULT_WORKERS
    grid_size: GridSize = 14
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    gradient_tolerance: PositiveScalar = DEFAULT_GRADIENT_TOLERANCE
    finite_difference_step: PositiveScalar = DEFAULT_FINITE_DIFFERENCE_STEP
    refinement_grid_sizes: GridSchedule = DEFAULT_GRID_SIZES

    @model_validator(mode="after")
    def complete_material_support_fits_grid(self) -> Self:
        if 3 * 4 >= self.grid_size:
            raise ValueError("material-curvature bandwidth four requires 12 < grid size")
        if self.refinement_grid_sizes[0] != self.grid_size:
            raise ValueError("the search grid must be the first refinement grid")
        if any(grid_size <= 12 for grid_size in self.refinement_grid_sizes):
            raise ValueError("every refinement grid must retain bandwidth-four material support")
        return self


class ThetaRayInvariants(_ExperimentModel):
    enstrophy_quadratic: PositiveScalar
    stretching_cubic: FiniteScalar
    dissipation_quadratic: PositiveScalar
    log_theta_maximum: FiniteScalar
    theta_maximum: PositiveScalar

    @model_validator(mode="after")
    def derived_saturation_values_are_consistent(self) -> Self:
        if self.stretching_cubic == 0.0:
            raise ValueError("stored stretching must be nonzero")
        expected_log_theta = (
            math.log(27.0 / (256.0 * PUBLISHED_CUBIC_CONSTANT))
            + 4.0 * math.log(abs(self.stretching_cubic))
            - 3.0 * math.log(self.enstrophy_quadratic)
            - 3.0 * math.log(self.dissipation_quadratic)
        )
        if not _numerically_equal(self.log_theta_maximum, expected_log_theta):
            raise ValueError("stored log Theta is inconsistent with the ray invariants")
        if not _positively_relatively_equal(
            self.theta_maximum,
            math.exp(expected_log_theta),
        ):
            raise ValueError("stored Theta is inconsistent with its logarithm")
        return self


class ThetaSearchCandidate(_ExperimentModel):
    start_index: NonnegativeCount
    iterations: NonnegativeCount
    family_converged: FamilyConvergedFlag
    termination_reason: SearchTermination
    parameters: FamilyParameterSchedule
    invariants: ThetaRayInvariants
    family_stationarity_residual: NonnegativeScalar
    minimum_mode_energy_fraction: UnitFraction

    @model_validator(mode="after")
    def parameter_derived_fields_are_consistent(self) -> Self:
        parameters = np.asarray(self.parameters, dtype=np.float64)
        norm_squared = float(np.dot(parameters, parameters))
        if not _numerically_equal(norm_squared, 1.0):
            raise ValueError("candidate parameters must retain unit normalization")
        expected_minimum = float(np.min(_mode_energy_fractions(parameters)))
        if not _numerically_equal(self.minimum_mode_energy_fraction, expected_minimum):
            raise ValueError("minimum mode energy fraction does not match the parameters")
        if self.invariants.stretching_cubic <= 0.0:
            raise ValueError("stored candidate orientation must have positive stretching")
        return self


class _TrustedCandidateReplay(_ExperimentModel):
    candidates: tuple[ThetaSearchCandidate, ...]


class StationarityEvidence(_ExperimentModel):
    family_stationarity_residual: NonnegativeScalar
    full_stationarity_residual: NonnegativeScalar
    full_gradient_bandwidth: ActiveBandwidth
    full_representative_mode_count: PositiveCount
    full_coordinate_count: PositiveCount
    finite_difference_coordinate_count: PositiveCount
    analytic_finite_difference_max_error: NonnegativeScalar


class MaterialCurvatureEvidence(_ExperimentModel):
    amplitude: PositiveScalar
    kinetic_energy: NonnegativeScalar
    enstrophy: PositiveScalar
    enstrophy_production: PositiveScalar
    second_enstrophy_derivative: FiniteScalar
    third_enstrophy_derivative: FiniteScalar
    q_over_production_squared: FiniteScalar
    first_log_saturation_derivative: FiniteScalar
    second_log_saturation_derivative: FiniteScalar
    finite_difference_third_derivative_error: NonnegativeScalar
    rhs_bandwidth: ActiveBandwidth
    second_material_bandwidth: ActiveBandwidth
    third_material_bandwidth: ActiveBandwidth

    @model_validator(mode="after")
    def logarithmic_derivatives_are_consistent(self) -> Self:
        expected_q_ratio = (
            self.enstrophy * self.second_enstrophy_derivative / self.enstrophy_production**2 - 2.0
        )
        expected_first_derivative = (
            self.second_enstrophy_derivative / self.enstrophy_production
            - 3.0 * self.enstrophy_production / self.enstrophy
        )
        expected_second_derivative = (
            self.third_enstrophy_derivative / self.enstrophy_production
            - (self.second_enstrophy_derivative / self.enstrophy_production) ** 2
            - 3.0 * self.second_enstrophy_derivative / self.enstrophy
            + 3.0 * (self.enstrophy_production / self.enstrophy) ** 2
        )
        if not _numerically_equal(self.q_over_production_squared, expected_q_ratio):
            raise ValueError("stored Q ratio is inconsistent with E, E prime, and E double prime")
        if not _numerically_equal(
            self.first_log_saturation_derivative,
            expected_first_derivative,
        ):
            raise ValueError("stored first logarithmic derivative is inconsistent")
        if not _numerically_equal(
            self.second_log_saturation_derivative,
            expected_second_derivative,
        ):
            raise ValueError("stored material curvature is inconsistent")
        return self


class RefinementEvidence(_ExperimentModel):
    grid_size: GridSize
    invariants: ThetaRayInvariants
    stationarity: StationarityEvidence
    curvature: MaterialCurvatureEvidence


class ThetaSearchReport(_ExperimentModel):
    config: ThetaSearchConfig
    refinement_grid_sizes: GridSchedule
    evidence_tier: EvidenceLevel = E1_EVIDENCE_LEVEL
    scope_label: ScopeLabel = NO_PROOF_SCOPE
    residual_metric: ResidualMetricLabel = RESIDUAL_METRIC
    seed: RandomSeed
    random_starts: PositiveCount
    canonical_starts: PositiveCount
    total_starts: PositiveCount
    iterations_per_start: PositiveCount
    workers: PositiveCount
    family_support: FourierSupport
    candidates: tuple[ThetaSearchCandidate, ...]
    best: ThetaSearchCandidate
    refinements: tuple[RefinementEvidence, ...]

    @model_validator(mode="after")
    def persisted_evidence_is_self_consistent(self, info: ValidationInfo) -> Self:
        _validate_report_counts(self)
        operators = SpectralOperators(_spectral_config(self.config.grid_size, self.config))
        for candidate in self.candidates:
            _validate_candidate_summary(candidate, self.config, operators)
        expected_candidates = (
            info.context.candidates
            if isinstance(info.context, _TrustedCandidateReplay)
            else _search_candidates(self.config.model_copy(update={"workers": 1}))
        )
        _validate_candidate_replays(self, expected_candidates)
        _validate_best_selection(self)
        _validate_refinement_schedule(self)
        for refinement in self.refinements:
            _validate_refinement_summary(refinement, self.best, self.config)
        return self


def _spectral_config(grid_size: GridSize, config: ThetaSearchConfig) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=grid_size,
        viscosity=config.viscosity,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=4,
        absolute_tolerance=DEFAULT_ABSOLUTE_TOLERANCE,
        relative_tolerance=DEFAULT_RELATIVE_TOLERANCE,
    )


def _canonical_representative(mode: FourierMode) -> bool:
    return next(component for component in mode if component != 0) > 0


def representative_cube_support(bandwidth: ActiveBandwidth) -> FourierSupport:
    modes = (
        (first, second, third)
        for first in range(-bandwidth, bandwidth + 1)
        for second in range(-bandwidth, bandwidth + 1)
        for third in range(-bandwidth, bandwidth + 1)
        if (first, second, third) != (0, 0, 0)
    )
    return tuple(mode for mode in modes if _canonical_representative(mode))


def _mode_index(mode: FourierMode, grid_size: GridSize) -> FourierMode:
    return tuple(component % grid_size for component in mode)  # type: ignore[return-value]


def _transverse_basis(mode: FourierMode) -> tuple[npt.NDArray[np.float64], ...]:
    unit_mode = np.asarray(mode, dtype=np.float64)
    unit_mode /= np.linalg.norm(unit_mode)
    reference_axis = np.zeros(3, dtype=np.float64)
    reference_axis[int(np.argmin(np.abs(unit_mode)))] = 1.0
    first = np.cross(reference_axis, unit_mode)
    first /= np.linalg.norm(first)
    second = np.cross(unit_mode, first)
    return first, second


def _normalized_parameters(parameters: ParameterVector) -> ParameterVector:
    norm = float(np.linalg.norm(parameters))
    if norm == 0.0:
        raise ValueError("Fourier parameters must not all vanish")
    return np.asarray(parameters / norm, dtype=np.float64)


def velocity_from_parameters(
    operators: SpectralOperators,
    support: FourierSupport,
    parameters: ParameterVector,
) -> FourierVelocityField:
    if parameters.shape != (PARAMETERS_PER_MODE * len(support),):
        raise ValueError("parameter vector has the wrong size for its Fourier support")
    normalized = _normalized_parameters(parameters) / math.sqrt(operators.volume)
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode_index, mode in enumerate(support):
        offset = PARAMETERS_PER_MODE * mode_index
        first, second = _transverse_basis(mode)
        coefficient = (
            complex(normalized[offset], normalized[offset + 1]) * first
            + complex(normalized[offset + 2], normalized[offset + 3]) * second
        )
        index = _mode_index(mode, operators.grid_size)
        negative_mode = (-mode[0], -mode[1], -mode[2])
        negative_index = _mode_index(negative_mode, operators.grid_size)
        velocity_hat[:, index[0], index[1], index[2]] = coefficient
        velocity_hat[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(
            coefficient
        )
    return operators.project(velocity_hat)


def parameters_from_velocity(
    operators: SpectralOperators,
    support: FourierSupport,
    velocity_hat: FourierVelocityField,
) -> ParameterVector:
    projected = operators.project(velocity_hat)
    parameters = np.empty(PARAMETERS_PER_MODE * len(support), dtype=np.float64)
    for mode_index, mode in enumerate(support):
        offset = PARAMETERS_PER_MODE * mode_index
        first, second = _transverse_basis(mode)
        coefficient = projected[:, *_mode_index(mode, operators.grid_size)]
        first_coefficient = np.vdot(first, coefficient)
        second_coefficient = np.vdot(second, coefficient)
        parameters[offset : offset + PARAMETERS_PER_MODE] = (
            first_coefficient.real,
            first_coefficient.imag,
            second_coefficient.real,
            second_coefficient.imag,
        )
    return _normalized_parameters(parameters)


def _cross(
    left: npt.NDArray[np.float64],
    right: npt.NDArray[np.float64],
) -> npt.NDArray[np.float64]:
    return np.stack(
        (
            left[1] * right[2] - left[2] * right[1],
            left[2] * right[0] - left[0] * right[2],
            left[0] * right[1] - left[1] * right[0],
        )
    )


def _linearized_nonlinear_hat(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    velocity_hat = operators.project(velocity_hat)
    direction_hat = operators.project(direction_hat)
    velocity = operators.inverse_real(velocity_hat)
    vorticity = operators.inverse_real(operators.curl_hat(velocity_hat))
    direction = operators.inverse_real(direction_hat)
    direction_vorticity = operators.inverse_real(operators.curl_hat(direction_hat))
    return operators.project(
        operators.forward(_cross(direction, vorticity) + _cross(velocity, direction_vorticity))
    )


def _linearized_rhs_hat(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_direction = operators.project(direction_hat)
    return np.asarray(
        _linearized_nonlinear_hat(operators, velocity_hat, projected_direction)
        - operators.config.viscosity * operators.wave_number_squared * projected_direction,
        dtype=np.complex128,
    )


def _ray_invariants(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> ThetaRayInvariants:
    velocity_hat = operators.project(velocity_hat)
    vorticity_hat = operators.curl_hat(velocity_hat)
    nonlinear_hat = operators.nonlinear_hat(velocity_hat)
    lambda_velocity_hat = operators.wave_number_squared * velocity_hat
    enstrophy = 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)
    stretching = operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(nonlinear_hat),
    )
    dissipation = operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(lambda_velocity_hat),
    )
    if enstrophy <= 0.0 or dissipation <= 0.0 or stretching == 0.0:
        raise ValueError("Theta requires positive enstrophy, dissipation, and nonzero stretching")
    log_theta = (
        math.log(27.0 / (256.0 * PUBLISHED_CUBIC_CONSTANT))
        + 4.0 * math.log(abs(stretching))
        - 3.0 * math.log(enstrophy)
        - 3.0 * math.log(dissipation)
    )
    return ThetaRayInvariants(
        enstrophy_quadratic=float(enstrophy),
        stretching_cubic=float(stretching),
        dissipation_quadratic=float(dissipation),
        log_theta_maximum=float(log_theta),
        theta_maximum=float(math.exp(log_theta)),
    )


def _basis_direction_hat(
    operators: SpectralOperators,
    mode: FourierMode,
    component: NonnegativeCount,
) -> FourierVelocityField:
    first, second = _transverse_basis(mode)
    spatial_basis = first if component < 2 else second
    coefficient = spatial_basis.astype(np.complex128)
    if component % 2:
        coefficient *= 1j
    direction_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    index = _mode_index(mode, operators.grid_size)
    negative = (-mode[0], -mode[1], -mode[2])
    negative_index = _mode_index(negative, operators.grid_size)
    direction_hat[:, index[0], index[1], index[2]] = coefficient
    direction_hat[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(
        coefficient
    )
    return direction_hat


def _log_theta_directional_derivative(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
    invariants: ThetaRayInvariants,
) -> FiniteScalar:
    velocity_hat = operators.project(velocity_hat)
    direction_hat = operators.project(direction_hat)
    vorticity_hat = operators.curl_hat(velocity_hat)
    direction_vorticity_hat = operators.curl_hat(direction_hat)
    nonlinear_hat = operators.nonlinear_hat(velocity_hat)
    nonlinear_direction_hat = _linearized_nonlinear_hat(
        operators,
        velocity_hat,
        direction_hat,
    )
    lambda_velocity_hat = operators.wave_number_squared * velocity_hat
    lambda_direction_hat = operators.wave_number_squared * direction_hat
    enstrophy_derivative = operators.energy_inner_product(
        vorticity_hat,
        direction_vorticity_hat,
    )
    stretching_derivative = operators.energy_inner_product(
        direction_vorticity_hat,
        operators.curl_hat(nonlinear_hat),
    ) + operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(nonlinear_direction_hat),
    )
    dissipation_derivative = operators.energy_inner_product(
        direction_vorticity_hat,
        operators.curl_hat(lambda_velocity_hat),
    ) + operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(lambda_direction_hat),
    )
    return float(
        4.0 * stretching_derivative / invariants.stretching_cubic
        - 3.0 * enstrophy_derivative / invariants.enstrophy_quadratic
        - 3.0 * dissipation_derivative / invariants.dissipation_quadratic
    )


def _log_theta_gradient(
    operators: SpectralOperators,
    support: FourierSupport,
    velocity_hat: FourierVelocityField,
) -> ParameterVector:
    invariants = _ray_invariants(operators, velocity_hat)
    gradient = np.empty(PARAMETERS_PER_MODE * len(support), dtype=np.float64)
    for mode_index, mode in enumerate(support):
        offset = PARAMETERS_PER_MODE * mode_index
        for component in range(PARAMETERS_PER_MODE):
            gradient[offset + component] = _log_theta_directional_derivative(
                operators,
                velocity_hat,
                _basis_direction_hat(operators, mode, component),
                invariants,
            )
    return np.asarray(gradient / math.sqrt(operators.volume), dtype=np.float64)


def _translation_tangents(
    support: FourierSupport,
    parameters: ParameterVector,
) -> tuple[ParameterVector, ParameterVector, ParameterVector]:
    tangents = (
        np.zeros_like(parameters),
        np.zeros_like(parameters),
        np.zeros_like(parameters),
    )
    for mode_index, mode in enumerate(support):
        offset = PARAMETERS_PER_MODE * mode_index
        for axis in range(3):
            wave_number = mode[axis]
            tangent = tangents[axis]
            tangent[offset] = -wave_number * parameters[offset + 1]
            tangent[offset + 1] = wave_number * parameters[offset]
            tangent[offset + 2] = -wave_number * parameters[offset + 3]
            tangent[offset + 3] = wave_number * parameters[offset + 2]
    return tangents


def _project_gauges(
    support: FourierSupport,
    parameters: ParameterVector,
    gradient: ParameterVector,
) -> ParameterVector:
    gauge_vectors = (parameters, *_translation_tangents(support, parameters))
    projected = gradient.copy()
    orthonormal: list[ParameterVector] = []
    for gauge in gauge_vectors:
        candidate = gauge.copy()
        for previous in orthonormal:
            candidate -= float(np.dot(candidate, previous)) * previous
        norm = float(np.linalg.norm(candidate))
        if norm > 1.0e-14:
            orthonormal.append(candidate / norm)
    for gauge in orthonormal:
        projected -= float(np.dot(projected, gauge)) * gauge
    return np.asarray(projected, dtype=np.float64)


def _mode_energy_fractions(parameters: ParameterVector) -> ParameterVector:
    normalized = _normalized_parameters(parameters)
    reshaped = normalized.reshape((-1, PARAMETERS_PER_MODE))
    return np.asarray(np.sum(reshaped**2, axis=1), dtype=np.float64)


def _require_invariants_equal(
    observed: ThetaRayInvariants,
    expected: ThetaRayInvariants,
    statement: str,
) -> None:
    values = (
        (observed.enstrophy_quadratic, expected.enstrophy_quadratic),
        (observed.stretching_cubic, expected.stretching_cubic),
        (observed.dissipation_quadratic, expected.dissipation_quadratic),
        (observed.log_theta_maximum, expected.log_theta_maximum),
        (observed.theta_maximum, expected.theta_maximum),
    )
    if any(not _numerically_equal(left, right) for left, right in values):
        raise ValueError(statement)


def _candidates_match(
    observed: ThetaSearchCandidate,
    expected: ThetaSearchCandidate,
) -> bool:
    if (
        observed.start_index != expected.start_index
        or observed.iterations != expected.iterations
        or observed.family_converged != expected.family_converged
        or observed.termination_reason is not expected.termination_reason
    ):
        return False
    observed_parameters = np.asarray(observed.parameters, dtype=np.float64)
    expected_parameters = np.asarray(expected.parameters, dtype=np.float64)
    if not np.allclose(
        observed_parameters,
        expected_parameters,
        rtol=MACHINE_SCALE_TOLERANCE,
        atol=MACHINE_SCALE_TOLERANCE,
    ):
        return False
    invariant_values = (
        (observed.invariants.enstrophy_quadratic, expected.invariants.enstrophy_quadratic),
        (observed.invariants.stretching_cubic, expected.invariants.stretching_cubic),
        (observed.invariants.dissipation_quadratic, expected.invariants.dissipation_quadratic),
        (observed.invariants.log_theta_maximum, expected.invariants.log_theta_maximum),
        (observed.invariants.theta_maximum, expected.invariants.theta_maximum),
        (observed.family_stationarity_residual, expected.family_stationarity_residual),
        (observed.minimum_mode_energy_fraction, expected.minimum_mode_energy_fraction),
    )
    return all(_numerically_equal(left, right) for left, right in invariant_values)


def _validate_candidate_replays(
    report: ThetaSearchReport,
    expected_candidates: tuple[ThetaSearchCandidate, ...],
) -> None:
    observed_by_index = {candidate.start_index: candidate for candidate in report.candidates}
    for expected in expected_candidates:
        observed = observed_by_index[expected.start_index]
        if not _candidates_match(observed, expected):
            raise ValueError("candidate does not replay from its configured deterministic start")


def _validate_report_counts(report: ThetaSearchReport) -> None:
    if report.seed != report.config.seed:
        raise ValueError("report seed must match the embedded config")
    if report.random_starts != report.config.starts:
        raise ValueError("random start count must match the embedded config")
    if report.canonical_starts != 1:
        raise ValueError("the search must retain exactly one canonical-seeded start")
    if report.total_starts != report.random_starts + report.canonical_starts:
        raise ValueError("total start count must equal random plus canonical starts")
    if report.iterations_per_start != report.config.iterations:
        raise ValueError("iteration budget must match the embedded config")
    if report.workers != report.config.workers:
        raise ValueError("worker count must match the embedded config")
    if report.refinement_grid_sizes != report.config.refinement_grid_sizes:
        raise ValueError("report refinement schedule must match the embedded config")
    if report.family_support != MINIMAL_REPRESENTATIVE_SUPPORT:
        raise ValueError("report family support must be the five-mode rank-three network")
    if len(report.candidates) != report.total_starts:
        raise ValueError("candidate summaries must retain every configured start")
    expected_indices = tuple(range(report.total_starts))
    observed_indices = tuple(sorted(candidate.start_index for candidate in report.candidates))
    if observed_indices != expected_indices:
        raise ValueError("candidate start indices must be unique and complete")


def _validate_candidate_summary(
    candidate: ThetaSearchCandidate,
    config: ThetaSearchConfig,
    operators: SpectralOperators,
) -> None:
    expected_convergence = candidate.family_stationarity_residual <= config.gradient_tolerance
    if candidate.family_converged != expected_convergence:
        raise ValueError("family convergence flag must match the configured residual tolerance")
    if candidate.iterations > config.iterations:
        raise ValueError("candidate iterations must not exceed the configured budget")
    if candidate.family_converged:
        if candidate.termination_reason is not SearchTermination.FAMILY_TOLERANCE:
            raise ValueError("a converged candidate must terminate at the family tolerance")
    elif candidate.termination_reason is SearchTermination.FAMILY_TOLERANCE:
        raise ValueError("an unconverged candidate cannot claim family-tolerance termination")
    if candidate.termination_reason is SearchTermination.ITERATION_BUDGET:
        if candidate.iterations != config.iterations:
            raise ValueError("iteration-budget termination must exhaust the configured budget")
    elif candidate.iterations == config.iterations and not candidate.family_converged:
        raise ValueError(
            "an exhausted unconverged candidate must report iteration-budget termination"
        )

    parameters = np.asarray(candidate.parameters, dtype=np.float64)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    expected_invariants = _ray_invariants(operators, velocity_hat)
    if expected_invariants.stretching_cubic <= 0.0:
        raise ValueError("candidate parameters must replay the positive-stretching orientation")
    _require_invariants_equal(
        candidate.invariants,
        expected_invariants,
        "candidate invariants do not replay from the stored parameters",
    )
    gradient = _project_gauges(
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
        _log_theta_gradient(operators, MINIMAL_REPRESENTATIVE_SUPPORT, velocity_hat),
    )
    expected_residual = float(np.linalg.norm(gradient))
    if not _numerically_equal(candidate.family_stationarity_residual, expected_residual):
        raise ValueError("candidate residual does not replay from the stored parameters")


def _validate_best_selection(report: ThetaSearchReport) -> None:
    if report.best not in report.candidates:
        raise ValueError("best candidate must be retained in the candidate summaries")
    best_objective = max(candidate.invariants.log_theta_maximum for candidate in report.candidates)
    if report.best.invariants.log_theta_maximum != best_objective:
        raise ValueError("best candidate must maximize the recorded log Theta objective")


def _validate_refinement_schedule(report: ThetaSearchReport) -> None:
    if not report.refinements:
        raise ValueError("report must contain nonempty refinement evidence")
    observed_grids = tuple(refinement.grid_size for refinement in report.refinements)
    if observed_grids != report.refinement_grid_sizes:
        raise ValueError("refinement evidence must exactly follow the configured grid schedule")


def _validate_refinement_summary(
    refinement: RefinementEvidence,
    best: ThetaSearchCandidate,
    config: ThetaSearchConfig,
) -> None:
    _require_invariants_equal(
        refinement.invariants,
        best.invariants,
        "refinement ray invariants must transfer from the best candidate",
    )
    stationarity = refinement.stationarity
    if not _numerically_equal(
        stationarity.family_stationarity_residual,
        best.family_stationarity_residual,
    ):
        raise ValueError("refinement family residual must transfer from the best candidate")
    if stationarity.full_gradient_bandwidth != FULL_GRADIENT_BANDWIDTH:
        raise ValueError("full stationarity evidence must cover twice the active bandwidth")
    if stationarity.full_representative_mode_count != EXPECTED_FULL_REPRESENTATIVE_MODE_COUNT:
        raise ValueError("full stationarity evidence has the wrong representative mode count")
    if stationarity.full_coordinate_count != EXPECTED_FULL_COORDINATE_COUNT:
        raise ValueError("full stationarity evidence has the wrong real coordinate count")
    if (
        stationarity.finite_difference_coordinate_count
        != EXPECTED_FINITE_DIFFERENCE_COORDINATE_COUNT
    ):
        raise ValueError("finite-difference evidence has the wrong coordinate count")

    invariants = refinement.invariants
    curvature = refinement.curvature
    expected_amplitude = (
        4.0
        * config.viscosity
        * invariants.dissipation_quadratic
        / (3.0 * invariants.stretching_cubic)
    )
    expected_kinetic_energy = expected_amplitude**2
    expected_enstrophy = invariants.enstrophy_quadratic * expected_amplitude**2
    expected_production = (
        invariants.stretching_cubic * expected_amplitude**3
        - config.viscosity * invariants.dissipation_quadratic * expected_amplitude**2
    )
    ray_values = (
        (curvature.amplitude, expected_amplitude),
        (curvature.kinetic_energy, expected_kinetic_energy),
        (curvature.enstrophy, expected_enstrophy),
        (curvature.enstrophy_production, expected_production),
    )
    if any(not _numerically_equal(left, right) for left, right in ray_values):
        raise ValueError("material evidence does not match the stored ray invariants")
    if (
        curvature.rhs_bandwidth,
        curvature.second_material_bandwidth,
        curvature.third_material_bandwidth,
    ) != (2, 3, 4):
        raise ValueError("material evidence must retain complete bandwidths two, three, and four")

    expected = _refinement_evidence(
        config,
        refinement.grid_size,
        np.asarray(best.parameters, dtype=np.float64),
    )
    stationarity_values = (
        (
            stationarity.family_stationarity_residual,
            expected.stationarity.family_stationarity_residual,
        ),
        (
            stationarity.full_stationarity_residual,
            expected.stationarity.full_stationarity_residual,
        ),
        (
            stationarity.analytic_finite_difference_max_error,
            expected.stationarity.analytic_finite_difference_max_error,
        ),
    )
    if any(not _numerically_equal(left, right) for left, right in stationarity_values):
        raise ValueError("stationarity evidence does not replay from the best candidate")
    curvature_values = (
        (curvature.amplitude, expected.curvature.amplitude),
        (curvature.kinetic_energy, expected.curvature.kinetic_energy),
        (curvature.enstrophy, expected.curvature.enstrophy),
        (curvature.enstrophy_production, expected.curvature.enstrophy_production),
        (
            curvature.second_enstrophy_derivative,
            expected.curvature.second_enstrophy_derivative,
        ),
        (
            curvature.third_enstrophy_derivative,
            expected.curvature.third_enstrophy_derivative,
        ),
        (
            curvature.q_over_production_squared,
            expected.curvature.q_over_production_squared,
        ),
        (
            curvature.first_log_saturation_derivative,
            expected.curvature.first_log_saturation_derivative,
        ),
        (
            curvature.second_log_saturation_derivative,
            expected.curvature.second_log_saturation_derivative,
        ),
        (
            curvature.finite_difference_third_derivative_error,
            expected.curvature.finite_difference_third_derivative_error,
        ),
    )
    if any(not _numerically_equal(left, right) for left, right in curvature_values):
        raise ValueError("material evidence does not replay from the best candidate")


def _candidate_from_parameters(
    start_index: NonnegativeCount,
    iterations: NonnegativeCount,
    termination_reason: SearchTermination,
    parameters: ParameterVector,
    operators: SpectralOperators,
) -> ThetaSearchCandidate:
    parameters = _normalized_parameters(parameters)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    invariants = _ray_invariants(operators, velocity_hat)
    if invariants.stretching_cubic < 0.0:
        parameters = -parameters
        velocity_hat = -velocity_hat
        invariants = _ray_invariants(operators, velocity_hat)
    gradient = _project_gauges(
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
        _log_theta_gradient(operators, MINIMAL_REPRESENTATIVE_SUPPORT, velocity_hat),
    )
    return ThetaSearchCandidate(
        start_index=start_index,
        iterations=iterations,
        family_converged=termination_reason is SearchTermination.FAMILY_TOLERANCE,
        termination_reason=termination_reason,
        parameters=tuple(float(value) for value in parameters),
        invariants=invariants,
        family_stationarity_residual=float(np.linalg.norm(gradient)),
        minimum_mode_energy_fraction=float(np.min(_mode_energy_fractions(parameters))),
    )


def _optimize_parameters(
    config: ThetaSearchConfig,
    start_index: NonnegativeCount,
    initial_parameters: ParameterVector,
) -> ThetaSearchCandidate:
    operators = SpectralOperators(_spectral_config(config.grid_size, config))
    parameters = _normalized_parameters(initial_parameters)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    objective = _ray_invariants(operators, velocity_hat).log_theta_maximum
    previous_gradient: ParameterVector | None = None
    previous_direction: ParameterVector | None = None
    for iteration in range(config.iterations):
        gradient = _project_gauges(
            MINIMAL_REPRESENTATIVE_SUPPORT,
            parameters,
            _log_theta_gradient(
                operators,
                MINIMAL_REPRESENTATIVE_SUPPORT,
                velocity_hat,
            ),
        )
        residual = float(np.linalg.norm(gradient))
        if residual <= config.gradient_tolerance:
            return _candidate_from_parameters(
                start_index,
                iteration,
                SearchTermination.FAMILY_TOLERANCE,
                parameters,
                operators,
            )
        direction = gradient
        if previous_gradient is not None and previous_direction is not None:
            denominator = float(np.dot(previous_gradient, previous_gradient))
            beta = max(
                0.0,
                float(np.dot(gradient, gradient - previous_gradient)) / denominator,
            )
            direction = gradient + beta * previous_direction
            direction = _project_gauges(
                MINIMAL_REPRESENTATIVE_SUPPORT,
                parameters,
                direction,
            )
            if float(np.dot(gradient, direction)) <= 0.0:
                direction = gradient
        slope = float(np.dot(gradient, direction))
        step = INITIAL_LINE_SEARCH_STEP
        accepted = False
        while step >= MINIMUM_LINE_SEARCH_STEP:
            candidate_parameters = _normalized_parameters(parameters + step * direction)
            candidate_velocity = velocity_from_parameters(
                operators,
                MINIMAL_REPRESENTATIVE_SUPPORT,
                candidate_parameters,
            )
            candidate_objective = _ray_invariants(
                operators,
                candidate_velocity,
            ).log_theta_maximum
            if candidate_objective >= objective + ARMIJO_FRACTION * step * slope:
                accepted = True
                break
            step *= 0.5
        if not accepted:
            return _candidate_from_parameters(
                start_index,
                iteration,
                SearchTermination.LINE_SEARCH_FAILURE,
                parameters,
                operators,
            )
        previous_gradient = gradient
        previous_direction = direction
        parameters = candidate_parameters
        velocity_hat = candidate_velocity
        objective = candidate_objective
    budget_candidate = _candidate_from_parameters(
        start_index,
        config.iterations,
        SearchTermination.ITERATION_BUDGET,
        parameters,
        operators,
    )
    if budget_candidate.family_stationarity_residual <= config.gradient_tolerance:
        return _candidate_from_parameters(
            start_index,
            config.iterations,
            SearchTermination.FAMILY_TOLERANCE,
            parameters,
            operators,
        )
    return budget_candidate


def _optimize_start(payload: tuple[ThetaSearchConfig, int]) -> ThetaSearchCandidate:
    config, start_index = payload
    rng = np.random.default_rng(config.seed + start_index)
    parameters = rng.standard_normal(PARAMETERS_PER_MODE * len(MINIMAL_REPRESENTATIVE_SUPPORT))
    return _optimize_parameters(config, start_index, parameters)


def _canonical_start(config: ThetaSearchConfig) -> ThetaSearchCandidate:
    operators = SpectralOperators(_spectral_config(config.grid_size, config))
    parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.05,
        new_mode_energy_share=0.8,
        relative_phase_radians=math.pi / 2.0,
        vertical_helicity=HelicitySign.NEGATIVE,
        oblique_helicity=HelicitySign.POSITIVE,
    )
    family_config = operators.config.model_copy(update={"active_bandwidth": 1})
    family = minimal_connected_rank_three_family(family_config, parameters)
    initial = parameters_from_velocity(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        normalized_mode_network_hat(family),
    )
    rng = np.random.default_rng(config.seed - 1 if config.seed else 0)
    perturbed = _normalized_parameters(initial + 1.0e-3 * rng.standard_normal(initial.size))
    return _optimize_parameters(config, config.starts, perturbed)


def _finite_difference_gradient_error(
    operators: SpectralOperators,
    support: FourierSupport,
    parameters: ParameterVector,
    analytic_gradient: ParameterVector,
    step: PositiveScalar,
) -> NonnegativeScalar:
    errors: list[float] = []
    checked_indices = np.unique(
        np.linspace(0, parameters.size - 1, min(16, parameters.size), dtype=np.int64)
    )
    for parameter_index in checked_indices:
        direction = np.zeros_like(parameters)
        direction[parameter_index] = 1.0
        plus = velocity_from_parameters(operators, support, parameters + step * direction)
        minus = velocity_from_parameters(operators, support, parameters - step * direction)
        finite_difference = (
            _ray_invariants(operators, plus).log_theta_maximum
            - _ray_invariants(operators, minus).log_theta_maximum
        ) / (2.0 * step)
        errors.append(abs(finite_difference - analytic_gradient[parameter_index]))
    return float(max(errors))


def _support_bandwidth(field: FourierVelocityField, tolerance: PositiveScalar) -> ActiveBandwidth:
    grid_size = field.shape[1]
    indices = np.argwhere(np.max(np.abs(field), axis=0) > tolerance)
    if indices.size == 0:
        return 1
    signed = np.where(indices <= grid_size // 2, indices, indices - grid_size)
    return max(1, int(np.max(np.abs(signed))))


def _validated_material_input(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    active_bandwidth: ActiveBandwidth,
) -> FourierVelocityField:
    if velocity_hat.shape != operators.velocity_shape:
        raise ValueError(f"velocity field must have shape {operators.velocity_shape}")
    if operators.grid_size <= 12 * active_bandwidth:
        raise ValueError("material curvature requires grid size > 12 * active bandwidth")
    if not np.all(np.isfinite(velocity_hat)):
        raise ValueError("material-curvature input must contain only finite coefficients")
    scale = float(np.max(np.abs(velocity_hat)))
    numerical_zero = MACHINE_SCALE_TOLERANCE * scale
    active_indices = np.max(np.abs(velocity_hat), axis=0) > numerical_zero
    if np.any(active_indices):
        actual_bandwidth = int(np.max(np.abs(operators.mode_numbers[:, active_indices])))
        if actual_bandwidth > active_bandwidth:
            raise ValueError("velocity support exceeds the certified active bandwidth")
    projected = operators.project(velocity_hat)
    if float(np.max(np.abs(projected - velocity_hat))) > numerical_zero:
        raise ValueError(
            "material-curvature input must already be dealiased, divergence free, and mean zero"
        )
    return projected


@validate_call(config=PUBLIC_VALIDATION_CONFIG, validate_return=True)
def material_third_enstrophy_derivative(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    active_bandwidth: ActiveBandwidth,
) -> FiniteScalar:
    velocity_hat = _validated_material_input(
        operators,
        velocity_hat,
        active_bandwidth,
    )
    rhs_hat = operators.rhs_hat(velocity_hat)
    second_material_hat = _linearized_rhs_hat(operators, velocity_hat, rhs_hat)
    third_material_hat = np.asarray(
        2.0 * operators.nonlinear_hat(rhs_hat)
        + _linearized_rhs_hat(operators, velocity_hat, second_material_hat),
        dtype=np.complex128,
    )
    result = float(
        3.0
        * operators.energy_inner_product(
            operators.curl_hat(rhs_hat),
            operators.curl_hat(second_material_hat),
        )
        + operators.energy_inner_product(
            operators.curl_hat(velocity_hat),
            operators.curl_hat(third_material_hat),
        )
    )
    if not math.isfinite(result):
        raise ValueError("material third enstrophy derivative must be finite")
    return result


def _material_evidence(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
    invariants: ThetaRayInvariants,
    finite_difference_step: PositiveScalar,
    active_bandwidth: ActiveBandwidth,
) -> MaterialCurvatureEvidence:
    amplitude = (
        4.0
        * operators.config.viscosity
        * invariants.dissipation_quadratic
        / (3.0 * invariants.stretching_cubic)
    )
    velocity_hat = amplitude * shape_hat
    diagnostics = compute_critical_efficiency_diagnostics(operators, velocity_hat)
    third_derivative = material_third_enstrophy_derivative(
        operators,
        velocity_hat,
        active_bandwidth,
    )
    production = diagnostics.enstrophy_production
    enstrophy = diagnostics.enstrophy
    second_derivative = diagnostics.second_enstrophy_derivative
    q_value = enstrophy * second_derivative - 2.0 * production**2
    first_log_derivative = second_derivative / production - 3.0 * production / enstrophy
    second_log_derivative = (
        third_derivative / production
        - (second_derivative / production) ** 2
        - 3.0 * second_derivative / enstrophy
        + 3.0 * (production / enstrophy) ** 2
    )
    rhs_hat = operators.rhs_hat(velocity_hat)
    second_material_hat = _linearized_rhs_hat(operators, velocity_hat, rhs_hat)
    plus = compute_critical_efficiency_diagnostics(
        operators,
        velocity_hat + finite_difference_step * rhs_hat,
    ).second_enstrophy_derivative
    minus = compute_critical_efficiency_diagnostics(
        operators,
        velocity_hat - finite_difference_step * rhs_hat,
    ).second_enstrophy_derivative
    finite_difference = (plus - minus) / (2.0 * finite_difference_step)
    third_material_hat = np.asarray(
        2.0 * operators.nonlinear_hat(rhs_hat)
        + _linearized_rhs_hat(operators, velocity_hat, second_material_hat),
        dtype=np.complex128,
    )
    return MaterialCurvatureEvidence(
        amplitude=float(amplitude),
        kinetic_energy=float(diagnostics.kinetic_energy),
        enstrophy=float(enstrophy),
        enstrophy_production=float(production),
        second_enstrophy_derivative=float(second_derivative),
        third_enstrophy_derivative=float(third_derivative),
        q_over_production_squared=float(q_value / production**2),
        first_log_saturation_derivative=float(first_log_derivative),
        second_log_saturation_derivative=float(second_log_derivative),
        finite_difference_third_derivative_error=float(abs(finite_difference - third_derivative)),
        rhs_bandwidth=_support_bandwidth(rhs_hat, 1.0e-10),
        second_material_bandwidth=_support_bandwidth(second_material_hat, 1.0e-10),
        third_material_bandwidth=_support_bandwidth(third_material_hat, 1.0e-10),
    )


def _refinement_evidence(
    config: ThetaSearchConfig,
    grid_size: GridSize,
    parameters: ParameterVector,
) -> RefinementEvidence:
    operators = SpectralOperators(_spectral_config(grid_size, config))
    family_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    invariants = _ray_invariants(operators, family_hat)
    if invariants.stretching_cubic < 0.0:
        parameters = -parameters
        family_hat = -family_hat
        invariants = _ray_invariants(operators, family_hat)
    family_gradient = _project_gauges(
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
        _log_theta_gradient(
            operators,
            MINIMAL_REPRESENTATIVE_SUPPORT,
            family_hat,
        ),
    )
    full_support = representative_cube_support(2)
    full_parameters = parameters_from_velocity(operators, full_support, family_hat)
    full_gradient = _project_gauges(
        full_support,
        full_parameters,
        _log_theta_gradient(operators, full_support, family_hat),
    )
    finite_difference_error = _finite_difference_gradient_error(
        operators,
        full_support,
        full_parameters,
        full_gradient,
        config.finite_difference_step,
    )
    return RefinementEvidence(
        grid_size=grid_size,
        invariants=invariants,
        stationarity=StationarityEvidence(
            family_stationarity_residual=float(np.linalg.norm(family_gradient)),
            full_stationarity_residual=float(np.linalg.norm(full_gradient)),
            full_gradient_bandwidth=FULL_GRADIENT_BANDWIDTH,
            full_representative_mode_count=len(full_support),
            full_coordinate_count=PARAMETERS_PER_MODE * len(full_support),
            finite_difference_coordinate_count=min(16, full_parameters.size),
            analytic_finite_difference_max_error=finite_difference_error,
        ),
        curvature=_material_evidence(
            operators,
            family_hat,
            invariants,
            config.finite_difference_step,
            1,
        ),
    )


def _search_candidates(config: ThetaSearchConfig) -> tuple[ThetaSearchCandidate, ...]:
    payloads = tuple((config, start_index) for start_index in range(config.starts))
    if config.workers == 1:
        candidates = tuple(_optimize_start(payload) for payload in payloads)
    else:
        with ProcessPoolExecutor(max_workers=config.workers) as executor:
            candidates = tuple(executor.map(_optimize_start, payloads))
    return (*candidates, _canonical_start(config))


def run_theta_search(config: ThetaSearchConfig) -> ThetaSearchReport:
    candidates = _search_candidates(config)
    best = max(candidates, key=lambda candidate: candidate.invariants.log_theta_maximum)
    parameters = np.asarray(best.parameters, dtype=np.float64)
    refinements = tuple(
        _refinement_evidence(config, grid_size, parameters)
        for grid_size in config.refinement_grid_sizes
    )
    unvalidated_report = ThetaSearchReport.model_construct(
        config=config,
        refinement_grid_sizes=config.refinement_grid_sizes,
        seed=config.seed,
        random_starts=config.starts,
        canonical_starts=1,
        total_starts=config.starts + 1,
        iterations_per_start=config.iterations,
        workers=config.workers,
        family_support=MINIMAL_REPRESENTATIVE_SUPPORT,
        candidates=candidates,
        best=best,
        refinements=refinements,
    )
    return ThetaSearchReport.model_validate(
        unvalidated_report,
        context=_TrustedCandidateReplay(candidates=candidates),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search the five-mode rank-three network for stationary Theta shapes."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--starts", type=int, default=DEFAULT_STARTS)
    parser.add_argument("--iterations", type=int, default=DEFAULT_ITERATIONS)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--gradient-tolerance", type=float, default=DEFAULT_GRADIENT_TOLERANCE)
    parser.add_argument(
        "--finite-difference-step",
        type=float,
        default=DEFAULT_FINITE_DIFFERENCE_STEP,
    )
    return parser


def main(argv: Sequence[str] | None = None) -> ExitCode:
    namespace = _argument_parser().parse_args(argv)
    config = ThetaSearchConfig.model_validate(namespace, from_attributes=True)
    report = run_theta_search(config)
    sys.stdout.write(report.model_dump_json(indent=2))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
