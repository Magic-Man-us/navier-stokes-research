from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Sequence
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments.full_bandwidth_stationarity import (
    _enstrophy_coordinate_weights,
)
from ns_persistence.experiments.tangential_stationarity import (
    _linearized_nonlinear_hat,
    _log_theta_gradient,
    _mode_index,
    _transverse_basis,
    representative_cube_support,
    velocity_from_parameters,
)
from ns_persistence.lattice import integer_lattice_rank
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    AbsoluteTolerance,
    ActiveBandwidth,
    ExitCode,
    FourierSupport,
    FourierVelocityField,
    GridSize,
    LatticeRank,
    RandomSeed,
    RelativeTolerance,
    SideLength,
    Viscosity,
)

type ParameterVector = npt.NDArray[np.float64]
type Gramian = tuple[tuple[float, ...], ...]
type WardDefects = tuple[float, float, float, float]

FiniteScalar = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite dynamic-frame value"),
]
PositiveScalar = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive dynamic-frame value"),
]
NonnegativeScalar = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Non-negative dynamic-frame value"),
]
PositiveCount = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Positive dynamic-frame count"),
]
EvidenceTier = Literal["E1"]
ScopeLabel = Literal["finite_fourier_finite_frame_no_global_claim"]

E1_EVIDENCE_TIER: EvidenceTier = "E1"
FINITE_FRAME_SCOPE: ScopeLabel = "finite_fourier_finite_frame_no_global_claim"
DEFAULT_SEED: RandomSeed = 5
DEFAULT_ACTIVE_BANDWIDTH: ActiveBandwidth = 1
DEFAULT_DIRECTION_COUNT: PositiveCount = 6
DEFAULT_GRID_SIZE: GridSize = 26
DEFAULT_VISCOSITY: Viscosity = 0.01
DEFAULT_SIDE_LENGTH: SideLength = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE: AbsoluteTolerance = 1.0e-12
DEFAULT_RELATIVE_TOLERANCE: RelativeTolerance = 1.0e-12
DEFAULT_SUPPORT_TOLERANCE: PositiveScalar = 1.0e-10
RANK_RELATIVE_TOLERANCE = 128.0 * np.finfo(np.float64).eps


class _DynamicFrameModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DynamicFrameConfig(_DynamicFrameModel):
    seed: RandomSeed = DEFAULT_SEED
    active_bandwidth: ActiveBandwidth = DEFAULT_ACTIVE_BANDWIDTH
    direction_count: PositiveCount = DEFAULT_DIRECTION_COUNT
    grid_size: GridSize = DEFAULT_GRID_SIZE
    viscosity: Viscosity = DEFAULT_VISCOSITY
    side_length: SideLength = DEFAULT_SIDE_LENGTH
    absolute_tolerance: AbsoluteTolerance = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: RelativeTolerance = DEFAULT_RELATIVE_TOLERANCE
    support_tolerance: PositiveScalar = DEFAULT_SUPPORT_TOLERANCE

    @property
    def residual_bandwidth(self) -> ActiveBandwidth:
        return 2 * self.active_bandwidth

    @property
    def certified_bandwidth(self) -> ActiveBandwidth:
        multiplier = max(3, self.direction_count + 1)
        return multiplier * self.active_bandwidth

    @model_validator(mode="after")
    def complete_residual_and_frame_fit_strict_cutoff(self) -> Self:
        if 3 * self.certified_bandwidth >= self.grid_size:
            raise ValueError(
                "grid size must satisfy 3 * certified bandwidth < grid size"
            )
        return self


class DynamicFramePrefixEvidence(_DynamicFrameModel):
    direction_count: PositiveCount
    numerical_rank: PositiveCount
    gramian: Gramian
    singular_values: tuple[NonnegativeScalar, ...]
    residual_actions: tuple[FiniteScalar, ...]
    observed_residual_norm: NonnegativeScalar
    orthogonal_residual_norm: NonnegativeScalar
    orthogonal_fraction: NonnegativeScalar

    @model_validator(mode="after")
    def dimensions_and_gramian_are_consistent(self) -> Self:
        count = self.direction_count
        if (
            len(self.gramian) != count
            or any(len(row) != count for row in self.gramian)
            or len(self.singular_values) != count
            or len(self.residual_actions) != count
        ):
            raise ValueError("prefix arrays must match the direction count")
        if self.numerical_rank > count:
            raise ValueError("prefix rank cannot exceed its direction count")
        for row_index, row in enumerate(self.gramian):
            if not math.isclose(row[row_index], 1.0, rel_tol=1.0e-10, abs_tol=1.0e-10):
                raise ValueError("every stored frame direction must have unit enstrophy norm")
            for column_index, value in enumerate(row):
                if not math.isclose(
                    value,
                    self.gramian[column_index][row_index],
                    rel_tol=1.0e-12,
                    abs_tol=1.0e-12,
                ):
                    raise ValueError("stored Gramian must be symmetric")
        if self.orthogonal_fraction > 1.0 + 1.0e-12:
            raise ValueError("an orthogonal residual fraction cannot exceed one")
        return self


class DynamicFrameEvidence(_DynamicFrameModel):
    config: DynamicFrameConfig
    evidence_tier: EvidenceTier = E1_EVIDENCE_TIER
    scope_label: ScopeLabel = FINITE_FRAME_SCOPE
    support_rank: LatticeRank
    active_support: FourierSupport
    residual_support: FourierSupport
    certified_bandwidth: ActiveBandwidth
    frame_bandwidths: tuple[ActiveBandwidth, ...]
    enstrophy: PositiveScalar
    stretching: PositiveScalar
    dissipation: PositiveScalar
    ray_optimum_amplitude: PositiveScalar
    full_dual_enstrophy_residual: PositiveScalar
    ward_defects: WardDefects
    maximum_support_leakage: NonnegativeScalar
    prefixes: tuple[DynamicFramePrefixEvidence, ...]

    @model_validator(mode="after")
    def report_is_complete_and_pythagorean(self) -> Self:
        config = self.config
        if self.support_rank != 3:
            raise ValueError("dynamic-frame evidence requires exact rank-three support")
        if self.certified_bandwidth != config.certified_bandwidth:
            raise ValueError("stored certified bandwidth does not match the configuration")
        if self.residual_support != representative_cube_support(config.residual_bandwidth):
            raise ValueError("stored residual support is not the complete doubled cube")
        expected_frame_bandwidths = tuple(
            (index + 2) * config.active_bandwidth
            for index in range(config.direction_count)
        )
        if self.frame_bandwidths != expected_frame_bandwidths:
            raise ValueError("stored frame bandwidths do not match the Krylov recurrence")
        if tuple(prefix.direction_count for prefix in self.prefixes) != tuple(
            range(1, config.direction_count + 1)
        ):
            raise ValueError("one ordered prefix is required for every frame direction")
        for prefix in self.prefixes:
            reconstructed = math.hypot(
                prefix.observed_residual_norm,
                prefix.orthogonal_residual_norm,
            )
            if not math.isclose(
                reconstructed,
                self.full_dual_enstrophy_residual,
                rel_tol=1.0e-10,
                abs_tol=1.0e-10,
            ):
                raise ValueError("prefix residual decomposition is not Pythagorean")
            expected_fraction = (
                prefix.orthogonal_residual_norm / self.full_dual_enstrophy_residual
            )
            if not math.isclose(
                prefix.orthogonal_fraction,
                expected_fraction,
                rel_tol=1.0e-10,
                abs_tol=1.0e-10,
            ):
                raise ValueError("stored orthogonal fraction does not match the residual norms")
        return self


def _enstrophy_inner_product(
    operators: SpectralOperators,
    left_hat: FourierVelocityField,
    right_hat: FourierVelocityField,
) -> float:
    return operators.energy_inner_product(
        operators.curl_hat(left_hat),
        operators.curl_hat(right_hat),
    )


def _normalize_enstrophy(
    operators: SpectralOperators,
    field_hat: FourierVelocityField,
) -> FourierVelocityField:
    squared_norm = _enstrophy_inner_product(operators, field_hat, field_hat)
    if not math.isfinite(squared_norm) or squared_norm <= 0.0:
        raise ValueError("dynamic-frame fields require positive finite enstrophy norm")
    return np.asarray(field_hat / math.sqrt(squared_norm), dtype=np.complex128)


def _translation_gauges(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
) -> tuple[FourierVelocityField, FourierVelocityField, FourierVelocityField]:
    return tuple(
        np.asarray(1j * operators.wave_numbers[axis] * shape_hat, dtype=np.complex128)
        for axis in range(3)
    )  # type: ignore[return-value]


def _orthogonal_gauges(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
) -> tuple[FourierVelocityField, ...]:
    orthogonal: list[FourierVelocityField] = []
    for gauge_hat in (shape_hat, *_translation_gauges(operators, shape_hat)):
        candidate_hat = gauge_hat.copy()
        for previous_hat in orthogonal:
            candidate_hat -= (
                _enstrophy_inner_product(operators, previous_hat, candidate_hat)
                * previous_hat
            )
        squared_norm = _enstrophy_inner_product(operators, candidate_hat, candidate_hat)
        if squared_norm > RANK_RELATIVE_TOLERANCE:
            orthogonal.append(
                np.asarray(candidate_hat / math.sqrt(squared_norm), dtype=np.complex128)
            )
    return tuple(orthogonal)


def _horizontal_field(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
    field_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_hat = operators.project(field_hat).copy()
    for gauge_hat in _orthogonal_gauges(operators, shape_hat):
        projected_hat -= (
            _enstrophy_inner_product(operators, gauge_hat, projected_hat) * gauge_hat
        )
    return operators.project(projected_hat)


def _positive_shape_and_invariants(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
) -> tuple[FourierVelocityField, float, float]:
    shape_hat = operators.project(shape_hat)
    nonlinear_hat = operators.nonlinear_hat(shape_hat)
    lambda_shape_hat = operators.wave_number_squared * shape_hat
    stretching = _enstrophy_inner_product(operators, shape_hat, nonlinear_hat)
    if stretching < 0.0:
        shape_hat = -shape_hat
        nonlinear_hat = operators.nonlinear_hat(shape_hat)
        lambda_shape_hat = operators.wave_number_squared * shape_hat
        stretching = _enstrophy_inner_product(operators, shape_hat, nonlinear_hat)
    dissipation = _enstrophy_inner_product(operators, shape_hat, lambda_shape_hat)
    if not math.isfinite(stretching) or stretching <= 0.0:
        raise ValueError("dynamic-frame shape must have positive finite stretching")
    if not math.isfinite(dissipation) or dissipation <= 0.0:
        raise ValueError("dynamic-frame shape must have positive finite dissipation")
    return np.asarray(shape_hat, dtype=np.complex128), stretching, dissipation


def _normalized_vector_field(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
) -> FourierVelocityField:
    nonlinear_hat = operators.nonlinear_hat(shape_hat)
    lambda_shape_hat = operators.wave_number_squared * shape_hat
    enstrophy = 0.5 * _enstrophy_inner_product(operators, shape_hat, shape_hat)
    stretching = _enstrophy_inner_product(operators, shape_hat, nonlinear_hat)
    dissipation = _enstrophy_inner_product(operators, shape_hat, lambda_shape_hat)
    viscosity = operators.config.viscosity
    amplitude = 4.0 * viscosity * dissipation / (3.0 * stretching)
    radial_rate = viscosity * dissipation / (6.0 * enstrophy)
    return _horizontal_field(
        operators,
        shape_hat,
        amplitude * nonlinear_hat
        - viscosity * lambda_shape_hat
        - radial_rate * shape_hat,
    )


def _linearized_normalized_vector_field(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    nonlinear_hat = operators.nonlinear_hat(shape_hat)
    nonlinear_direction_hat = _linearized_nonlinear_hat(
        operators,
        shape_hat,
        direction_hat,
    )
    lambda_shape_hat = operators.wave_number_squared * shape_hat
    lambda_direction_hat = operators.wave_number_squared * direction_hat
    enstrophy = 0.5 * _enstrophy_inner_product(operators, shape_hat, shape_hat)
    enstrophy_derivative = _enstrophy_inner_product(
        operators,
        shape_hat,
        direction_hat,
    )
    stretching = _enstrophy_inner_product(operators, shape_hat, nonlinear_hat)
    stretching_derivative = _enstrophy_inner_product(
        operators,
        direction_hat,
        nonlinear_hat,
    ) + _enstrophy_inner_product(
        operators,
        shape_hat,
        nonlinear_direction_hat,
    )
    dissipation = _enstrophy_inner_product(operators, shape_hat, lambda_shape_hat)
    dissipation_derivative = 2.0 * _enstrophy_inner_product(
        operators,
        direction_hat,
        lambda_shape_hat,
    )
    viscosity = operators.config.viscosity
    amplitude = 4.0 * viscosity * dissipation / (3.0 * stretching)
    amplitude_derivative = (
        4.0
        * viscosity
        * (dissipation_derivative * stretching - dissipation * stretching_derivative)
        / (3.0 * stretching**2)
    )
    radial_rate = viscosity * dissipation / (6.0 * enstrophy)
    radial_rate_derivative = (
        viscosity
        * (
            dissipation_derivative * enstrophy
            - dissipation * enstrophy_derivative
        )
        / (6.0 * enstrophy**2)
    )
    derivative_hat = (
        amplitude_derivative * nonlinear_hat
        + amplitude * nonlinear_direction_hat
        - viscosity * lambda_direction_hat
        - radial_rate_derivative * shape_hat
        - radial_rate * direction_hat
    )
    return _horizontal_field(operators, shape_hat, derivative_hat)


def _bandwidth_mask(
    operators: SpectralOperators,
    bandwidth: ActiveBandwidth,
) -> npt.NDArray[np.bool_]:
    return np.asarray(
        np.all(np.abs(operators.mode_numbers) <= bandwidth, axis=0),
        dtype=np.bool_,
    )


def _truncate_certified_support(
    operators: SpectralOperators,
    field_hat: FourierVelocityField,
    bandwidth: ActiveBandwidth,
    tolerance: PositiveScalar,
) -> tuple[FourierVelocityField, float]:
    mask = _bandwidth_mask(operators, bandwidth)
    leakage = float(np.max(np.abs(field_hat[:, np.logical_not(mask)])))
    scale = max(1.0, float(np.max(np.abs(field_hat))))
    if leakage > tolerance * scale:
        raise ArithmeticError(
            f"generated field leaks outside certified bandwidth {bandwidth}"
        )
    retained_hat = field_hat.copy()
    retained_hat[:, np.logical_not(mask)] = 0.0
    if not np.all(np.isfinite(retained_hat)):
        raise ArithmeticError("dynamic-frame field contains a non-finite coefficient")
    return np.asarray(retained_hat, dtype=np.complex128), leakage


def _field_coordinates(
    operators: SpectralOperators,
    support: FourierSupport,
    field_hat: FourierVelocityField,
) -> ParameterVector:
    coordinates = np.empty(4 * len(support), dtype=np.float64)
    projected_hat = operators.project(field_hat)
    root_volume = math.sqrt(operators.volume)
    for support_index, mode in enumerate(support):
        coefficient = projected_hat[:, *_mode_index(mode, operators.grid_size)]
        first, second = _transverse_basis(mode)
        first_coefficient = np.vdot(first, coefficient)
        second_coefficient = np.vdot(second, coefficient)
        offset = 4 * support_index
        coordinates[offset : offset + 4] = root_volume * np.asarray(
            (
                first_coefficient.real,
                first_coefficient.imag,
                second_coefficient.real,
                second_coefficient.imag,
            ),
            dtype=np.float64,
        )
    return coordinates


def _orthonormalize_coordinates(
    coordinates: tuple[ParameterVector, ...],
) -> tuple[ParameterVector, ...]:
    result: list[ParameterVector] = []
    for coordinate in coordinates:
        candidate = coordinate.copy()
        for previous in result:
            candidate -= float(np.dot(previous, candidate)) * previous
        norm = float(np.linalg.norm(candidate))
        if norm > RANK_RELATIVE_TOLERANCE:
            result.append(np.asarray(candidate / norm, dtype=np.float64))
    return tuple(result)


def _residual_coordinates(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
    residual_support: FourierSupport,
    full_support: FourierSupport,
) -> tuple[ParameterVector, WardDefects]:
    gradient = _log_theta_gradient(operators, residual_support, shape_hat)
    residual_weights = _enstrophy_coordinate_weights(operators, residual_support)
    residual = np.zeros(4 * len(full_support), dtype=np.float64)
    full_indices = {mode: index for index, mode in enumerate(full_support)}
    for residual_index, mode in enumerate(residual_support):
        full_index = full_indices[mode]
        residual[4 * full_index : 4 * full_index + 4] = (
            gradient[4 * residual_index : 4 * residual_index + 4]
            / residual_weights[4 * residual_index : 4 * residual_index + 4]
        )

    full_weights = _enstrophy_coordinate_weights(operators, full_support)
    gauges = (shape_hat, *_translation_gauges(operators, shape_hat))
    gauge_coordinates = tuple(
        full_weights * _field_coordinates(operators, full_support, gauge_hat)
        for gauge_hat in gauges
    )
    ward_defects = tuple(float(np.dot(residual, gauge)) for gauge in gauge_coordinates)
    for gauge in _orthonormalize_coordinates(gauge_coordinates):
        residual -= float(np.dot(residual, gauge)) * gauge
    return np.asarray(residual, dtype=np.float64), ward_defects  # type: ignore[return-value]


def _prefix_evidence(
    direction_coordinates: tuple[ParameterVector, ...],
    residual: ParameterVector,
) -> tuple[DynamicFramePrefixEvidence, ...]:
    prefixes: list[DynamicFramePrefixEvidence] = []
    residual_squared = float(np.dot(residual, residual))
    for count in range(1, len(direction_coordinates) + 1):
        matrix = np.stack(direction_coordinates[:count], axis=1)
        gramian_array = matrix.T @ matrix
        left_vectors, singular_values, _ = np.linalg.svd(matrix, full_matrices=False)
        rank_threshold = (
            RANK_RELATIVE_TOLERANCE
            * max(matrix.shape)
            * float(singular_values[0])
        )
        rank = int(np.count_nonzero(singular_values > rank_threshold))
        observed = float(np.linalg.norm(left_vectors[:, :rank].T @ residual))
        orthogonal = math.sqrt(max(0.0, residual_squared - observed**2))
        prefixes.append(
            DynamicFramePrefixEvidence(
                direction_count=count,
                numerical_rank=rank,
                gramian=tuple(tuple(float(value) for value in row) for row in gramian_array),
                singular_values=tuple(float(value) for value in singular_values),
                residual_actions=tuple(float(value) for value in matrix.T @ residual),
                observed_residual_norm=observed,
                orthogonal_residual_norm=orthogonal,
                orthogonal_fraction=orthogonal / math.sqrt(residual_squared),
            )
        )
    return tuple(prefixes)


def run_dynamic_frame_case(config: DynamicFrameConfig) -> DynamicFrameEvidence:
    operators = SpectralOperators(
        SpectralRunConfig(
            grid_size=config.grid_size,
            viscosity=config.viscosity,
            side_length=config.side_length,
            seed=config.seed,
            active_bandwidth=config.certified_bandwidth,
            absolute_tolerance=config.absolute_tolerance,
            relative_tolerance=config.relative_tolerance,
        )
    )
    active_support = representative_cube_support(config.active_bandwidth)
    parameters = np.random.default_rng(config.seed).standard_normal(4 * len(active_support))
    shape_hat = _normalize_enstrophy(
        operators,
        velocity_from_parameters(operators, active_support, parameters),
    )
    shape_hat, stretching, dissipation = _positive_shape_and_invariants(
        operators,
        shape_hat,
    )
    enstrophy = 0.5 * _enstrophy_inner_product(operators, shape_hat, shape_hat)
    amplitude = 4.0 * config.viscosity * dissipation / (3.0 * stretching)

    residual_support = representative_cube_support(config.residual_bandwidth)
    full_support = representative_cube_support(config.certified_bandwidth)
    residual, ward_defects = _residual_coordinates(
        operators,
        shape_hat,
        residual_support,
        full_support,
    )
    residual_norm = float(np.linalg.norm(residual))
    if residual_norm <= 0.0:
        raise ArithmeticError("dynamic-frame residual must be nonzero")

    full_weights = _enstrophy_coordinate_weights(operators, full_support)
    direction_hat = _normalize_enstrophy(
        operators,
        _normalized_vector_field(operators, shape_hat),
    )
    direction_coordinates: list[ParameterVector] = []
    leakages: list[float] = []
    frame_bandwidths: list[ActiveBandwidth] = []
    for direction_index in range(config.direction_count):
        bandwidth = (direction_index + 2) * config.active_bandwidth
        direction_hat, leakage = _truncate_certified_support(
            operators,
            direction_hat,
            bandwidth,
            config.support_tolerance,
        )
        direction_hat = _normalize_enstrophy(operators, direction_hat)
        direction_coordinates.append(
            full_weights * _field_coordinates(operators, full_support, direction_hat)
        )
        leakages.append(leakage)
        frame_bandwidths.append(bandwidth)
        if direction_index + 1 < config.direction_count:
            direction_hat = _linearized_normalized_vector_field(
                operators,
                shape_hat,
                direction_hat,
            )

    return DynamicFrameEvidence(
        config=config,
        support_rank=integer_lattice_rank(active_support),
        active_support=active_support,
        residual_support=residual_support,
        certified_bandwidth=config.certified_bandwidth,
        frame_bandwidths=tuple(frame_bandwidths),
        enstrophy=float(enstrophy),
        stretching=float(stretching),
        dissipation=float(dissipation),
        ray_optimum_amplitude=float(amplitude),
        full_dual_enstrophy_residual=residual_norm,
        ward_defects=ward_defects,
        maximum_support_leakage=max(leakages, default=0.0),
        prefixes=_prefix_evidence(tuple(direction_coordinates), residual),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Measure the full finite-Fourier log-Theta residual outside a normalized "
            "Navier--Stokes Krylov frame."
        )
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--active-bandwidth", type=int, default=DEFAULT_ACTIVE_BANDWIDTH)
    parser.add_argument("--directions", type=int, default=DEFAULT_DIRECTION_COUNT)
    parser.add_argument("--grid-size", type=int, default=DEFAULT_GRID_SIZE)
    parser.add_argument("--viscosity", type=float, default=DEFAULT_VISCOSITY)
    parser.add_argument("--side-length", type=float, default=DEFAULT_SIDE_LENGTH)
    parser.add_argument("--support-tolerance", type=float, default=DEFAULT_SUPPORT_TOLERANCE)
    return parser


def main(argv: Sequence[str] | None = None) -> ExitCode:
    namespace = _argument_parser().parse_args(argv)
    config = DynamicFrameConfig(
        seed=namespace.seed,
        active_bandwidth=namespace.active_bandwidth,
        direction_count=namespace.directions,
        grid_size=namespace.grid_size,
        viscosity=namespace.viscosity,
        side_length=namespace.side_length,
        support_tolerance=namespace.support_tolerance,
    )
    evidence = run_dynamic_frame_case(config)
    sys.stdout.write(evidence.model_dump_json(indent=2))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
