from __future__ import annotations

from hashlib import sha256
from math import ceil, sqrt
from typing import Annotated, Literal, Self, cast

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from ns_persistence.models import FixedStepIntegrationConfig, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    AbsoluteTolerance,
    ActiveBandwidth,
    ArtifactPath,
    FourierFieldByteLength,
    FourierModeIndexVector,
    FourierVelocityCoefficient,
    FourierVelocityField,
    G2AliasChunkOrdinal,
    G2AliasReleaseOrdinal,
    G2AllocationCount,
    G2Binary64RatioTerm,
    G2BufferByteOffset,
    G2BufferSliceByteLength,
    G2CheckpointCount,
    G2CheckpointOrdinal,
    G2CheckpointStride,
    G2ComparisonByteCount,
    G2CompletedStepCount,
    G2DescriptorCloseOrdinal,
    G2DiskByteCount,
    G2HistoricalByteCount,
    G2OperationTraceEventIndex,
    G2OptimizerDiagnosticLengthScale,
    G2OptimizerFieldId,
    G2OptimizerFourierField,
    G2OptimizerProductionLengthScale,
    G2OptimizerRawScalar,
    G2OptimizerRelativeError,
    G2OptimizerRelativeTolerance,
    G2OptimizerScratchDirectory,
    G2OptimizerStructureTolerance,
    G2OptimizerTargetEnstrophy,
    G2OptimizerTransferEnstrophyTolerance,
    G2RegenerationOrdinal,
    G2ReleaseOrdinal,
    G2ReverseOrdinal,
    G2ReverseStepCount,
    G2ScratchDeviceId,
    G2ScratchInode,
    G2ScratchInventoryCount,
    G2SegmentOrdinal,
    G2TrajectoryCallCount,
    G2TransformCount,
    GatePassedFlag,
    GridSize,
    IntegrationStepCount,
    MeasuredEnstrophy,
    NonblankText,
    PhysicalTime,
    RandomSeed,
    RelativeTolerance,
    Sha256Digest,
    SideLength,
    StepIndex,
    TimeStep,
    VelocityShape,
    Viscosity,
    freeze_optimizer_fourier_field,
)

G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR: G2OptimizerRelativeTolerance = 1.0e-30
COMPLEX_DTYPE = np.dtype("<c16")


class _StrictFrozenJsonModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class _TransientArrayModel(_StrictFrozenJsonModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


def _require_field_shape(
    field: G2OptimizerFourierField,
    grid_size: GridSize,
) -> None:
    expected_shape = (3, grid_size, grid_size, grid_size)
    if field.shape != expected_shape:
        raise ValueError(f"optimizer Fourier field must have shape {expected_shape}")


def _canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=COMPLEX_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _same_field_bytes(
    observed: G2OptimizerFourierField,
    expected: FourierVelocityField,
) -> GatePassedFlag:
    observed_array = observed.as_array()
    return (
        observed_array.shape == expected.shape
        and observed_array.dtype.str == expected.dtype.str == COMPLEX_DTYPE.str
        and observed_array.flags.c_contiguous
        and expected.flags.c_contiguous
        and observed.to_bytes() == expected.tobytes(order="C")
    )


def _field_digest(field: G2OptimizerFourierField) -> Sha256Digest:
    return sha256(field.to_bytes()).hexdigest()


def _relative_error(
    left: G2OptimizerRawScalar,
    right: G2OptimizerRawScalar,
) -> G2OptimizerRelativeError:
    return abs(left - right) / max(
        abs(left),
        abs(right),
        G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
    )


def _field_relative_error(
    left: FourierVelocityField,
    right: FourierVelocityField,
) -> G2OptimizerRelativeError:
    return float(
        np.linalg.norm(left - right)
        / max(
            float(np.linalg.norm(left)),
            float(np.linalg.norm(right)),
            G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
        )
    )


def _is_positive_zero(coefficients: FourierVelocityCoefficient) -> GatePassedFlag:
    contiguous = np.ascontiguousarray(coefficients, dtype=COMPLEX_DTYPE)
    return contiguous.tobytes(order="C") == np.zeros_like(contiguous).tobytes(order="C")


def _direct_enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> MeasuredEnstrophy:
    curl = operators.curl_hat(field)
    return 0.5 * operators.energy_inner_product(curl, curl)


def _projected_enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> MeasuredEnstrophy:
    return _direct_enstrophy(operators, operators.project(field))


def _require_structure(
    operators: SpectralOperators,
    field: FourierVelocityField,
    tolerance: G2OptimizerRelativeTolerance,
) -> None:
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(field)
    divergence_relative = divergence_numerator / max(
        divergence_denominator,
        G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
    )
    physical = np.fft.ifftn(field, axes=(-3, -2, -1)) * operators.grid_size**3
    hermitian_relative = float(np.max(np.abs(physical.imag))) / max(
        float(np.max(np.abs(physical.real))),
        G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
    )
    if divergence_relative > tolerance or hermitian_relative > tolerance:
        raise ValueError("optimizer Fourier field failed divergence or Hermitian structure")
    if not _is_positive_zero(field[:, 0, 0, 0]):
        raise ValueError("optimizer Fourier field mean must be exact positive-zero")
    if not _is_positive_zero(field[:, ~operators.dealias_mask]):
        raise ValueError("optimizer Fourier field outside-mask coefficients must be positive-zero")


def _signed_mode_indices(
    grid_size: GridSize,
    target_grid_size: GridSize,
) -> FourierModeIndexVector:
    indices = np.arange(grid_size, dtype=np.int64)
    signed_modes = np.where(indices < grid_size // 2, indices, indices - grid_size)
    return np.asarray(signed_modes % target_grid_size, dtype=np.int64)


def _expected_resolution_transfer(
    request: G2ResolutionTransferRequest,
) -> FourierVelocityField:
    target = np.zeros(
        (3,) + (request.target_config.grid_size,) * 3,
        dtype=COMPLEX_DTYPE,
        order="C",
    )
    mapped = _signed_mode_indices(
        request.source_config.grid_size,
        request.target_config.grid_size,
    )
    components = np.arange(3)
    target[np.ix_(components, mapped, mapped, mapped)] = request.source_field.as_array()
    return target


def _expected_retraction_derivative(
    operators: SpectralOperators,
    base: FourierVelocityField,
    direction: FourierVelocityField,
    target_enstrophy: G2OptimizerTargetEnstrophy,
) -> FourierVelocityField:
    projected_base = operators.project(base)
    projected_direction = operators.project(direction)
    projected_for_normal = operators.project(projected_base)
    normal = _canonical_field(
        operators.project(operators.wave_number_squared * projected_for_normal)
    )
    base_enstrophy = _projected_enstrophy(operators, projected_base)
    coefficient = operators.energy_inner_product(normal, projected_direction) / (
        2.0 * base_enstrophy
    )
    return _canonical_field(
        sqrt(target_enstrophy / base_enstrophy)
        * operators.project(projected_direction - coefficient * projected_base)
    )


class G2ProductionH1Metric(_StrictFrozenJsonModel):
    metric_kind: Literal["h1"]
    length_scale: G2OptimizerProductionLengthScale


class G2FixedEnstrophyGeometryRequest(_TransientArrayModel):
    request_kind: Literal["fixed_enstrophy_geometry"]
    base_field_id: G2OptimizerFieldId
    covector_field_id: G2OptimizerFieldId
    base_field: G2OptimizerFourierField
    l2_covector: G2OptimizerFourierField
    target_enstrophy: G2OptimizerTargetEnstrophy
    length_scale: G2OptimizerDiagnosticLengthScale
    structure_tolerance: G2OptimizerStructureTolerance

    @model_validator(mode="after")
    def fields_are_unambiguous(self) -> Self:
        if self.base_field_id == self.covector_field_id:
            raise ValueError("geometry field identities must be distinct")
        if self.base_field.shape != self.l2_covector.shape:
            raise ValueError("geometry fields must have identical shapes")
        return self


class G2FixedEnstrophyGeometryResult(_TransientArrayModel):
    result_kind: Literal["fixed_enstrophy_geometry"]
    request: G2FixedEnstrophyGeometryRequest
    operator_config: SpectralRunConfig
    terminal_covector: G2OptimizerFourierField
    riesz_covector: G2OptimizerFourierField
    riesz_normal: G2OptimizerFourierField
    projected_tangent: G2OptimizerFourierField
    retraction_tangent: G2OptimizerFourierField

    @property
    def base_enstrophy(self) -> MeasuredEnstrophy:
        operators = SpectralOperators(self.operator_config)
        return _direct_enstrophy(
            operators,
            operators.project(self.request.base_field.as_array()),
        )

    @property
    def target_relative_error(self) -> G2OptimizerRelativeError:
        return _relative_error(self.base_enstrophy, self.request.target_enstrophy)

    @model_validator(mode="after")
    def result_is_reconstructed_and_passing(self) -> Self:
        operators = SpectralOperators(self.operator_config)
        _require_field_shape(self.request.base_field, self.operator_config.grid_size)
        projected_base = operators.project(self.request.base_field.as_array())
        projected_covector = operators.project(self.request.l2_covector.as_array())
        _require_structure(operators, projected_base, self.request.structure_tolerance)
        _require_structure(operators, projected_covector, self.request.structure_tolerance)
        if self.target_relative_error > self.request.structure_tolerance:
            raise ValueError("geometry base field is not on the requested enstrophy manifold")

        expected_normal = _canonical_field(
            operators.project(operators.wave_number_squared * projected_base)
        )
        multiplier = 1.0 + self.request.length_scale**2 * operators.wave_number_squared
        expected_riesz_covector = _canonical_field(projected_covector / multiplier)
        expected_riesz_normal = _canonical_field(expected_normal / multiplier)
        denominator = operators.energy_inner_product(expected_normal, expected_riesz_normal)
        if not np.isfinite(denominator) or denominator <= 0.0:
            raise ValueError("H1 normal has a nonpositive metric norm")
        gamma = (
            operators.energy_inner_product(expected_normal, expected_riesz_covector) / denominator
        )
        expected_tangent = _canonical_field(
            operators.project(expected_riesz_covector - gamma * expected_riesz_normal)
        )
        expected_derivative = _expected_retraction_derivative(
            operators,
            projected_base,
            expected_tangent,
            self.request.target_enstrophy,
        )
        expected_fields = (
            expected_normal,
            expected_riesz_covector,
            expected_riesz_normal,
            expected_tangent,
            expected_derivative,
        )
        observed_fields = (
            self.terminal_covector,
            self.riesz_covector,
            self.riesz_normal,
            self.projected_tangent,
            self.retraction_tangent,
        )
        if not all(
            _same_field_bytes(observed, expected)
            for observed, expected in zip(observed_fields, expected_fields, strict=True)
        ):
            raise ValueError("geometry result does not reconstruct from its retained request")
        for field in observed_fields:
            _require_structure(operators, field.as_array(), self.request.structure_tolerance)

        normal_norm = sqrt(
            max(operators.energy_inner_product(expected_normal, expected_normal), 0.0)
        )
        tangent_norm = sqrt(
            max(operators.energy_inner_product(expected_tangent, expected_tangent), 0.0)
        )
        tangency_error = abs(
            operators.energy_inner_product(expected_normal, expected_tangent)
        ) / max(
            normal_norm * tangent_norm,
            G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
        )
        if (
            tangency_error > self.request.structure_tolerance
            or _field_relative_error(
                _canonical_field(
                    operators.project(multiplier * operators.project(expected_riesz_covector))
                ),
                projected_covector,
            )
            > self.request.structure_tolerance
            or _field_relative_error(
                _canonical_field(
                    operators.project(multiplier * operators.project(expected_riesz_normal))
                ),
                expected_normal,
            )
            > self.request.structure_tolerance
        ):
            raise ValueError("geometry result failed its registered tolerance")
        return self


class G2RetractionRequest(_TransientArrayModel):
    request_kind: Literal["fixed_enstrophy_retraction"]
    base_field_id: G2OptimizerFieldId
    displacement_field_id: G2OptimizerFieldId
    base_field: G2OptimizerFourierField
    displacement: G2OptimizerFourierField
    target_enstrophy: G2OptimizerTargetEnstrophy
    structure_tolerance: G2OptimizerStructureTolerance

    @model_validator(mode="after")
    def fields_are_unambiguous(self) -> Self:
        if self.base_field_id == self.displacement_field_id:
            raise ValueError("retraction field identities must be distinct")
        if self.base_field.shape != self.displacement.shape:
            raise ValueError("retraction fields must have identical shapes")
        return self


class G2RetractionResult(_TransientArrayModel):
    result_kind: Literal["fixed_enstrophy_retraction"]
    request: G2RetractionRequest
    operator_config: SpectralRunConfig
    field: G2OptimizerFourierField

    @property
    def target_enstrophy(self) -> G2OptimizerTargetEnstrophy:
        return self.request.target_enstrophy

    @property
    def measured_enstrophy(self) -> MeasuredEnstrophy:
        return _direct_enstrophy(
            SpectralOperators(self.operator_config),
            self.field.as_array(),
        )

    @property
    def relative_error(self) -> G2OptimizerRelativeError:
        return _relative_error(self.measured_enstrophy, self.target_enstrophy)

    @property
    def field_sha256(self) -> Sha256Digest:
        return _field_digest(self.field)

    @model_validator(mode="after")
    def result_is_reconstructed_and_passing(self) -> Self:
        operators = SpectralOperators(self.operator_config)
        _require_field_shape(self.request.base_field, self.operator_config.grid_size)
        candidate = operators.project(
            self.request.base_field.as_array() + self.request.displacement.as_array()
        )
        candidate_enstrophy = _projected_enstrophy(operators, candidate)
        if not np.isfinite(candidate_enstrophy) or candidate_enstrophy <= 0.0:
            raise ValueError("retraction requires positive finite candidate enstrophy")
        expected = _canonical_field(
            operators.project(sqrt(self.request.target_enstrophy / candidate_enstrophy) * candidate)
        )
        if not _same_field_bytes(self.field, expected):
            raise ValueError("retraction result does not reconstruct from its retained request")
        _require_structure(
            operators,
            self.field.as_array(),
            self.request.structure_tolerance,
        )
        if self.relative_error > self.request.structure_tolerance:
            raise ValueError("retraction result failed its registered tolerance")
        return self


class G2ResolutionTransferRequest(_TransientArrayModel):
    request_kind: Literal["resolution_transfer"]
    source_field_id: G2OptimizerFieldId
    target_field_id: G2OptimizerFieldId
    source_config: SpectralRunConfig
    target_config: SpectralRunConfig
    source_field: G2OptimizerFourierField
    target_enstrophy: G2OptimizerTargetEnstrophy
    structure_tolerance: G2OptimizerStructureTolerance
    enstrophy_relative_tolerance: G2OptimizerTransferEnstrophyTolerance

    @model_validator(mode="after")
    def transfer_is_exactly_one_spatial_refinement(self) -> Self:
        if self.source_field_id == self.target_field_id:
            raise ValueError("resolution-transfer field identities must be distinct")
        _require_field_shape(self.source_field, self.source_config.grid_size)
        if self.target_config.grid_size != 2 * self.source_config.grid_size:
            raise ValueError("target grid size must be exactly twice the source grid size")
        if (
            self.target_config.viscosity != self.source_config.viscosity
            or self.target_config.side_length != self.source_config.side_length
            or self.target_config.seed != self.source_config.seed
            or self.target_config.active_bandwidth != self.source_config.active_bandwidth
            or self.target_config.absolute_tolerance != self.source_config.absolute_tolerance
            or self.target_config.relative_tolerance != self.source_config.relative_tolerance
        ):
            raise ValueError("resolution transfer may change only the spatial grid size")
        return self


class G2ResolutionTransferResult(_TransientArrayModel):
    result_kind: Literal["resolution_transfer"]
    request: G2ResolutionTransferRequest
    target_field: G2OptimizerFourierField

    @property
    def source_grid_size(self) -> GridSize:
        return self.request.source_config.grid_size

    @property
    def target_grid_size(self) -> GridSize:
        return self.request.target_config.grid_size

    @property
    def source_field_sha256(self) -> Sha256Digest:
        return _field_digest(self.request.source_field)

    @property
    def target_field_sha256(self) -> Sha256Digest:
        return _field_digest(self.target_field)

    @property
    def common_source_sha256(self) -> Sha256Digest:
        return self.source_field_sha256

    @property
    def common_target_sha256(self) -> Sha256Digest:
        mapped = _signed_mode_indices(self.source_grid_size, self.target_grid_size)
        components = np.arange(3)
        common = np.ascontiguousarray(
            self.target_field.as_array()[np.ix_(components, mapped, mapped, mapped)],
            dtype=COMPLEX_DTYPE,
        )
        return sha256(common.tobytes(order="C")).hexdigest()

    @property
    def source_enstrophy(self) -> MeasuredEnstrophy:
        return _direct_enstrophy(
            SpectralOperators(self.request.source_config),
            self.request.source_field.as_array(),
        )

    @property
    def target_measured_enstrophy(self) -> MeasuredEnstrophy:
        return _direct_enstrophy(
            SpectralOperators(self.request.target_config),
            self.target_field.as_array(),
        )

    @property
    def target_relative_error(self) -> G2OptimizerRelativeError:
        return _relative_error(self.target_measured_enstrophy, self.request.target_enstrophy)

    @property
    def enstrophy_relative_error(self) -> G2OptimizerRelativeError:
        return _relative_error(self.target_measured_enstrophy, self.source_enstrophy)

    @property
    def new_modes_positive_zero(self) -> GatePassedFlag:
        mapped = _signed_mode_indices(self.source_grid_size, self.target_grid_size)
        new_mode_mask = np.ones(self.target_field.shape[1:], dtype=np.bool_)
        new_mode_mask[np.ix_(mapped, mapped, mapped)] = False
        return _is_positive_zero(self.target_field.as_array()[:, new_mode_mask])

    @property
    def source_nyquist_positive_zero(self) -> GatePassedFlag:
        grid_size = self.source_grid_size
        nyquist_index = grid_size // 2
        mode_mask = np.zeros((grid_size, grid_size, grid_size), dtype=np.bool_)
        mode_mask[nyquist_index, :, :] = True
        mode_mask[:, nyquist_index, :] = True
        mode_mask[:, :, nyquist_index] = True
        return _is_positive_zero(self.request.source_field.as_array()[:, mode_mask])

    @property
    def target_structure_passed(self) -> GatePassedFlag:
        try:
            _require_structure(
                SpectralOperators(self.request.target_config),
                self.target_field.as_array(),
                self.request.structure_tolerance,
            )
        except ValueError:
            return False
        return True

    @model_validator(mode="after")
    def result_is_reconstructed_and_passing(self) -> Self:
        source_operators = SpectralOperators(self.request.source_config)
        target_operators = SpectralOperators(self.request.target_config)
        _require_structure(
            source_operators,
            self.request.source_field.as_array(),
            self.request.structure_tolerance,
        )
        expected = _expected_resolution_transfer(self.request)
        if not _same_field_bytes(self.target_field, expected):
            raise ValueError("resolution-transfer result changed a raw Fourier coefficient")
        _require_structure(
            target_operators,
            self.target_field.as_array(),
            self.request.structure_tolerance,
        )
        if not self.source_nyquist_positive_zero:
            raise ValueError("resolution-transfer source Nyquist modes must be positive-zero")
        if not self.new_modes_positive_zero:
            raise ValueError("resolution-transfer new modes must be positive-zero")
        if self.common_source_sha256 != self.common_target_sha256:
            raise ValueError("resolution transfer changed a common Fourier coefficient")
        if self.target_relative_error > self.request.structure_tolerance:
            raise ValueError("resolution-transfer target left the requested manifold")
        if self.enstrophy_relative_error > self.request.enstrophy_relative_tolerance:
            raise ValueError("resolution-transfer enstrophy changed")
        return self


G2_INTEGRATOR_LITERAL = "fixed-step-integrating-factor-rk4"
G2_DOMAIN_LITERAL = "unit-periodic-box"
G2_FOURIER_NORMALIZATION_LITERAL = "forward-divide-N-cubed-inverse-multiply-N-cubed"
G2_NONLINEARITY_LITERAL = "rotational-leray-u-cross-curl-u"
G2_PROJECTION_LITERAL = "fourier-leray-zero-mean"
G2_DEALIASING_LITERAL = "strict-componentwise-abs-k-less-than-N-over-3"
G2_RAW_CHECKPOINT_DTYPE = "<c16"
G2_RAW_CHECKPOINT_LAYOUT = "C"
G2_RAW_CHECKPOINT_FORMAT = "raw-no-header"
G2_COMPARISON_CHUNK_LIMIT = 1_048_576


class G2TrajectoryContext(_StrictFrozenJsonModel):
    grid_size: GridSize
    viscosity: Viscosity
    final_time: PhysicalTime
    time_step: TimeStep
    time_step_numerator: G2Binary64RatioTerm
    time_step_denominator: G2Binary64RatioTerm
    step_count: IntegrationStepCount
    side_length: SideLength
    seed: RandomSeed
    active_bandwidth: ActiveBandwidth | None
    absolute_tolerance: AbsoluteTolerance
    relative_tolerance: RelativeTolerance
    integrator: Literal["fixed-step-integrating-factor-rk4"]
    domain: Literal["unit-periodic-box"]
    fourier_normalization: Literal["forward-divide-N-cubed-inverse-multiply-N-cubed"]
    nonlinearity: Literal["rotational-leray-u-cross-curl-u"]
    projection: Literal["fourier-leray-zero-mean"]
    dealiasing: Literal["strict-componentwise-abs-k-less-than-N-over-3"]

    @property
    def digest(self) -> Sha256Digest:
        return sha256(self.model_dump_json().encode("utf-8")).hexdigest()

    @property
    def integration_config(self) -> FixedStepIntegrationConfig:
        return FixedStepIntegrationConfig(
            grid_size=self.grid_size,
            viscosity=self.viscosity,
            final_time=self.final_time,
            time_step=self.time_step,
            step_count=self.step_count,
            side_length=self.side_length,
            seed=self.seed,
            active_bandwidth=self.active_bandwidth,
            absolute_tolerance=self.absolute_tolerance,
            relative_tolerance=self.relative_tolerance,
        )

    @model_validator(mode="after")
    def trajectory_identity_is_exact(self) -> Self:
        numerator, denominator = self.time_step.as_integer_ratio()
        if (self.time_step_numerator, self.time_step_denominator) != (numerator, denominator):
            raise ValueError("trajectory timestep ratio does not match its binary64 value")
        if self.side_length != 1.0:
            raise ValueError("optimizer trajectory context requires the unit periodic box")
        if self.absolute_tolerance != 1.0e-12 or self.relative_tolerance != 1.0e-12:
            raise ValueError("optimizer trajectory tolerance must equal 1e-12")
        _ = self.integration_config
        return self


class G2ProductionCheckpointPolicy(_StrictFrozenJsonModel):
    policy_kind: Literal["production_sqrt"]


class G2CalibrationCheckpointPolicy(_StrictFrozenJsonModel):
    policy_kind: Literal["explicit_calibration"]
    checkpoint_stride: G2CheckpointStride


G2CheckpointPolicy = Annotated[
    G2ProductionCheckpointPolicy | G2CalibrationCheckpointPolicy,
    Field(discriminator="policy_kind"),
]


class G2CheckpointSchedule(_StrictFrozenJsonModel):
    policy: G2CheckpointPolicy
    grid_size: GridSize
    step_count: IntegrationStepCount
    checkpoint_stride: G2CheckpointStride
    indices: tuple[StepIndex, ...]
    checkpoint_count: G2CheckpointCount
    field_bytes: FourierFieldByteLength
    comparison_chunk_bytes: G2ComparisonByteCount
    checkpoint_disk_bytes: G2DiskByteCount
    historical_ceiling_bytes: G2HistoricalByteCount

    @model_validator(mode="after")
    def schedule_is_exact(self) -> Self:
        expected_stride = (
            ceil(sqrt(self.step_count))
            if isinstance(self.policy, G2ProductionCheckpointPolicy)
            else self.policy.checkpoint_stride
        )
        if expected_stride > self.step_count:
            raise ValueError("checkpoint stride must not exceed the trajectory step count")
        allowed_calibrations = {
            (32, 80, 1),
            (32, 80, 9),
            (32, 80, 80),
            (24, 16, 4),
            (24, 64, 8),
            (24, 144, 12),
        }
        if (
            isinstance(self.policy, G2CalibrationCheckpointPolicy)
            and (
                self.grid_size,
                self.step_count,
                expected_stride,
            )
            not in allowed_calibrations
        ):
            raise ValueError("explicit calibration checkpoint policy is not registered")
        expected_indices = tuple(
            sorted(
                {0, *range(expected_stride, self.step_count + 1, expected_stride), self.step_count}
            )
        )
        expected_count = ceil(self.step_count / expected_stride) + 1
        expected_field_bytes = 3 * self.grid_size**3 * COMPLEX_DTYPE.itemsize
        expected_chunk = min(expected_field_bytes // 2, G2_COMPARISON_CHUNK_LIMIT)
        expected = (
            expected_stride,
            expected_indices,
            expected_count,
            expected_field_bytes,
            expected_chunk,
            expected_count * expected_field_bytes,
            (expected_stride + 1) * expected_field_bytes + expected_chunk,
        )
        observed = (
            self.checkpoint_stride,
            self.indices,
            self.checkpoint_count,
            self.field_bytes,
            self.comparison_chunk_bytes,
            self.checkpoint_disk_bytes,
            self.historical_ceiling_bytes,
        )
        if observed != expected:
            raise ValueError("checkpoint schedule does not match the frozen formulas")
        return self


class G2RawCheckpointMetadata(_StrictFrozenJsonModel):
    path: ArtifactPath
    role: Literal["accepted_state_checkpoint"]
    step_index: StepIndex
    shape: VelocityShape
    dtype: Literal["<c16"]
    layout: Literal["C"]
    storage_format: Literal["raw-no-header"]
    byte_length: FourierFieldByteLength
    sha256: Sha256Digest


class G2CheckpointManifest(_StrictFrozenJsonModel):
    manifest_kind: Literal["segment_checkpoint_manifest"]
    trajectory_context_sha256: Sha256Digest
    schedule: G2CheckpointSchedule
    checkpoints: tuple[G2RawCheckpointMetadata, ...]

    @property
    def digest(self) -> Sha256Digest:
        return sha256(self.model_dump_json().encode("utf-8")).hexdigest()

    @model_validator(mode="after")
    def checkpoint_graph_is_exact(self) -> Self:
        if len(self.checkpoints) != self.schedule.checkpoint_count:
            raise ValueError("checkpoint manifest count does not match its schedule")
        observed_steps = tuple(item.step_index for item in self.checkpoints)
        if observed_steps != self.schedule.indices or len(set(observed_steps)) != len(
            observed_steps
        ):
            raise ValueError("checkpoint manifest steps do not match schedule order")
        expected_shape = (
            3,
            self.schedule.grid_size,
            self.schedule.grid_size,
            self.schedule.grid_size,
        )
        for item in self.checkpoints:
            expected_path = f"segment-checkpoints/state-{item.step_index:08d}.c16"
            if (
                item.path != expected_path
                or item.shape != expected_shape
                or item.byte_length != self.schedule.field_bytes
            ):
                raise ValueError("checkpoint manifest metadata changed")
        return self


class G2ObjectiveEvaluationRecord(_StrictFrozenJsonModel):
    record_kind: Literal["terminal_enstrophy_objective"]
    optimized_initial_sha256: Sha256Digest
    trajectory_context_sha256: Sha256Digest
    terminal_state_sha256: Sha256Digest
    terminal_step: StepIndex
    terminal_time: PhysicalTime
    terminal_enstrophy: MeasuredEnstrophy


class G2TransformEvidence(_StrictFrozenJsonModel):
    expected_forward_fft: G2TransformCount
    observed_forward_fft: G2TransformCount
    expected_inverse_fft: G2TransformCount
    observed_inverse_fft: G2TransformCount
    expected_total_fft: G2TransformCount
    observed_total_fft: G2TransformCount

    @model_validator(mode="after")
    def observed_counts_match_source_formulas(self) -> Self:
        if (
            self.expected_forward_fft != self.observed_forward_fft
            or self.expected_inverse_fft != self.observed_inverse_fft
            or self.expected_total_fft != self.observed_total_fft
            or self.expected_total_fft != self.expected_forward_fft + self.expected_inverse_fft
        ):
            raise ValueError("spectral transform evidence does not match frozen counts")
        return self


class G2AllocationEvidence(_StrictFrozenJsonModel):
    accepted_state: G2AllocationCount
    checkpoint_load: G2AllocationCount
    regenerated_state: G2AllocationCount
    comparison_chunk: G2AllocationCount
    terminal_state_snapshot: G2AllocationCount
    terminal_tangent_snapshot: G2AllocationCount
    accepted_initial_replay: G2AllocationCount
    initial_adjoint_covector_snapshot: G2AllocationCount
    raw_checkpoint_file: G2AllocationCount


class G2JobCallLedger(_StrictFrozenJsonModel):
    state_only_call: G2TrajectoryCallCount
    state_tangent_call: G2TrajectoryCallCount
    checkpointed_adjoint_call: G2TrajectoryCallCount
    diagnostic_call: G2TrajectoryCallCount


class G2PerCallOperationTrace(_StrictFrozenJsonModel):
    call_kind: Literal["state_only", "state_tangent", "checkpointed_adjoint"]
    events: tuple[NonblankText, ...]
    forward_steps: IntegrationStepCount
    regenerated_steps: G2ReverseStepCount
    reverse_steps: G2ReverseStepCount
    transforms: G2TransformEvidence
    allocations: G2AllocationEvidence

    @model_validator(mode="after")
    def counts_match_call_kind(self) -> Self:
        step_count = self.forward_steps
        if self.call_kind == "state_only":
            expected_transforms = (4 * step_count, 8 * step_count + 2)
            expected_allocations = G2AllocationEvidence(
                accepted_state=step_count + 1,
                checkpoint_load=0,
                regenerated_state=0,
                comparison_chunk=0,
                terminal_state_snapshot=1,
                terminal_tangent_snapshot=0,
                accepted_initial_replay=0,
                initial_adjoint_covector_snapshot=0,
                raw_checkpoint_file=0,
            )
            expected_progress = (0, 0)
        elif self.call_kind == "state_tangent":
            expected_transforms = (8 * step_count, 24 * step_count + 4)
            expected_allocations = G2AllocationEvidence(
                accepted_state=step_count + 1,
                checkpoint_load=0,
                regenerated_state=0,
                comparison_chunk=0,
                terminal_state_snapshot=1,
                terminal_tangent_snapshot=1,
                accepted_initial_replay=0,
                initial_adjoint_covector_snapshot=0,
                raw_checkpoint_file=0,
            )
            expected_progress = (0, 0)
        else:
            expected_transforms = (20 * step_count, 36 * step_count + 4)
            expected_allocations = None
            expected_progress = (step_count, step_count)
        observed_transforms = (
            self.transforms.observed_forward_fft,
            self.transforms.observed_inverse_fft,
        )
        if (
            observed_transforms != expected_transforms
            or (self.regenerated_steps, self.reverse_steps) != expected_progress
            or (expected_allocations is not None and self.allocations != expected_allocations)
        ):
            raise ValueError("operation trace differs from the frozen call formulas")
        return self


class G2EventPrefix(_StrictFrozenJsonModel):
    events: tuple[NonblankText, ...]


class G2PartialOperationTrace(_StrictFrozenJsonModel):
    call_kind: Literal["checkpointed_adjoint"]
    events: tuple[NonblankText, ...]
    event_prefix_sha256: Sha256Digest
    forward_fft: G2TransformCount
    inverse_fft: G2TransformCount
    forward_steps: G2CompletedStepCount
    regenerated_steps: G2ReverseStepCount
    reverse_steps: G2ReverseStepCount
    allocations: G2AllocationEvidence

    @model_validator(mode="after")
    def event_prefix_binds_every_observed_counter(self) -> Self:
        expected_digest = sha256(
            G2EventPrefix(events=self.events).model_dump_json().encode("utf-8")
        ).hexdigest()
        expected_allocations = (
            self.events.count("allocate:accepted_state"),
            self.events.count("allocate:checkpoint_load"),
            self.events.count("allocate:regenerated_state"),
            self.events.count("allocate:comparison_chunk"),
            self.events.count("allocate:terminal_state_snapshot"),
            self.events.count("allocate:terminal_tangent_snapshot"),
            self.events.count("allocate:accepted_initial_replay"),
            self.events.count("allocate:initial_adjoint_covector_snapshot"),
            self.events.count("allocate:raw_checkpoint_file"),
        )
        observed_allocations = (
            self.allocations.accepted_state,
            self.allocations.checkpoint_load,
            self.allocations.regenerated_state,
            self.allocations.comparison_chunk,
            self.allocations.terminal_state_snapshot,
            self.allocations.terminal_tangent_snapshot,
            self.allocations.accepted_initial_replay,
            self.allocations.initial_adjoint_covector_snapshot,
            self.allocations.raw_checkpoint_file,
        )
        if (
            not self.events
            or self.events[0] != "call_consumed"
            or self.events.count("call_consumed") != 1
            or self.event_prefix_sha256 != expected_digest
            or self.forward_fft != self.events.count("fft:forward")
            or self.inverse_fft != self.events.count("fft:inverse")
            or self.forward_steps != self.events.count("step:forward")
            or self.regenerated_steps != self.events.count("step:regenerated")
            or self.reverse_steps != self.events.count("step:reverse")
            or observed_allocations != expected_allocations
        ):
            raise ValueError("partial operation trace does not bind its append-only event prefix")
        return self


class G2AdjointFailureProgress(_StrictFrozenJsonModel):
    forward_step: StepIndex
    segment_left: StepIndex | None
    segment_right: StepIndex | None
    reverse_step: StepIndex | None

    @model_validator(mode="after")
    def segment_coordinates_are_coherent(self) -> Self:
        if (self.segment_left is None) != (self.segment_right is None):
            raise ValueError("failure progress must retain both segment endpoints")
        if self.segment_left is None:
            if self.reverse_step is not None:
                raise ValueError("failure progress cannot retain a reverse step without a segment")
        else:
            segment_right = self.segment_right
            if (
                segment_right is None
                or self.segment_left >= segment_right
                or (
                    self.reverse_step is not None
                    and not self.segment_left <= self.reverse_step < segment_right
                )
            ):
                raise ValueError("failure progress segment coordinates are inconsistent")
        return self


class G2StorageEvidence(_StrictFrozenJsonModel):
    field_bytes: FourierFieldByteLength
    comparison_chunk_bytes: G2ComparisonByteCount
    checkpoint_file_count: G2CheckpointCount
    checkpoint_disk_bytes: G2DiskByteCount
    maximum_live_accepted_states: G2AllocationCount
    maximum_live_comparison_buffers: G2AllocationCount
    maximum_live_comparison_bytes: G2HistoricalByteCount
    maximum_live_historical_bytes: G2HistoricalByteCount
    historical_ceiling_bytes: G2HistoricalByteCount

    @model_validator(mode="after")
    def historical_storage_is_bounded(self) -> Self:
        if self.maximum_live_comparison_buffers != 1:
            raise ValueError("checkpoint comparison must reuse exactly one buffer")
        if not 0 < self.maximum_live_comparison_bytes < self.field_bytes:
            raise ValueError("checkpoint comparison buffer must be smaller than one field")
        if self.maximum_live_comparison_bytes != self.comparison_chunk_bytes:
            raise ValueError("checkpoint comparison chunk size drifted")
        if self.checkpoint_disk_bytes != self.checkpoint_file_count * self.field_bytes:
            raise ValueError("checkpoint disk bytes differ from exact file storage")
        exact_historical_bytes = (
            self.maximum_live_accepted_states * self.field_bytes
            + self.maximum_live_comparison_bytes
        )
        if self.maximum_live_historical_bytes != exact_historical_bytes:
            raise ValueError("resident historical bytes differ from registered high water")
        if self.maximum_live_historical_bytes > self.historical_ceiling_bytes:
            raise ValueError("resident accepted-state history exceeded its ceiling")
        return self


class G2ReverseStepDigest(_StrictFrozenJsonModel):
    step_index: StepIndex
    recomputed_terminal_sha256: Sha256Digest
    incoming_covector_sha256: Sha256Digest
    initial_covector_sha256: Sha256Digest


class G2ScratchEvidence(_StrictFrozenJsonModel):
    root: G2OptimizerScratchDirectory
    inventory: tuple[ArtifactPath, ...]
    inventory_count: G2ScratchInventoryCount

    @model_validator(mode="after")
    def inventory_count_is_exact(self) -> Self:
        if (
            self.inventory_count != len(self.inventory)
            or tuple(sorted(self.inventory)) != self.inventory
        ):
            raise ValueError("scratch inventory is not canonical")
        return self


G2AdjointFailurePhase = Literal[
    "scratch_preflight",
    "initial_validation",
    "forward_step_write",
    "terminal_validation",
    "manifest_endpoint_validation",
    "segment_regeneration",
    "adjoint_step",
    "result_durability",
    "cleanup",
]

G2FailurePosition = Literal["before", "during", "after"]
G2PrimaryWriterRole = Literal["raw", "manifest", "precleanup", "accepted"]
G2WriterRole = Literal["raw", "manifest", "precleanup", "accepted", "failure_record"]
G2PrimaryWriterSubstage = Literal[
    "parent_open",
    "temporary_open",
    "write_first",
    "write_middle",
    "write_final",
    "stream_flush",
    "file_fsync",
    "replace",
    "parent_fsync",
    "file_close",
]
G2WriterSubstage = Literal[
    "parent_open",
    "temporary_open",
    "write_first",
    "write_middle",
    "write_final",
    "stream_flush",
    "file_fsync",
    "replace",
    "parent_fsync",
    "file_close",
    "cleanup_unlink",
    "cleanup_fsync",
]
G2RecordLifecycleInstance = Literal[
    "segment_mkdir",
    "segment_root_fsync",
    "segment_open_identity",
    "checkpoint_unlink_first",
    "checkpoint_unlink_interior",
    "checkpoint_unlink_last",
    "checkpoint_manifest_unlink",
    "segment_cleanup_fsync",
    "segment_rmdir",
    "segment_removal_root_fsync",
    "first_pathname_revalidation",
    "precleanup_unlink",
    "final_root_fsync",
    "final_inventory",
    "accepted_reread",
    "second_pathname_revalidation",
]
G2SetupSubstage = Literal[
    "integrator_construction",
    "operator_construction",
    "registry_configuration",
    "registry_entry",
]
G2ComputationSubstage = Literal[
    "accepted_state_projection",
    "accepted_state_registration",
    "accepted_state_structure",
    "accepted_initial_digest",
    "initial_enstrophy_validation",
    "step_zero_metadata",
    "step_zero_raw_registration",
    "forward_integrator_step",
    "forward_state_registration_replace",
    "forward_checkpoint_metadata",
    "forward_raw_registration",
    "terminal_state_structure",
    "terminal_state_digest",
    "objective_record_construction",
    "terminal_covector_construction",
    "terminal_covector_registration",
    "terminal_covector_digest",
    "terminal_covector_snapshot",
    "terminal_covector_output_registration",
    "accepted_state_release",
    "manifest_construction",
    "manifest_reread_validation",
    "checkpoint_inventory_validation",
    "checkpoint_registry_validation",
    "comparison_buffer_construction",
    "comparison_registration",
    "accepted_replay_projection",
    "accepted_replay_registration",
    "accepted_replay_digest_validation",
    "checkpoint_zero_comparison",
    "accepted_replay_release",
    "segment_history_empty_validation",
    "segment_manifest_validation",
    "checkpoint_load_allocation",
    "checkpoint_load_registration",
    "checkpoint_left_read_validation",
    "checkpoint_right_comparison_validation",
    "post_segment_inventory_validation",
    "final_segment_history_empty_validation",
    "regenerated_integrator_step",
    "regenerated_state_registration",
    "incoming_covector_digest",
    "adjoint_integrator_step",
    "recomputed_endpoint_canonicalization",
    "recomputed_endpoint_byte_equality",
    "initial_covector_canonicalization",
    "covector_registration_replace",
    "reverse_digest_record",
    "segment_token_release",
    "initial_covector_structure",
    "initial_covector_digest",
    "initial_covector_snapshot",
    "initial_covector_output_registration",
    "terminal_snapshot_allocation",
    "terminal_reload_registration",
    "terminal_checkpoint_read_validation",
    "terminal_snapshot_freeze",
    "terminal_output_registration",
    "terminal_physical_overlap",
    "terminal_reload_release",
    "operation_trace_finalize",
    "storage_evidence",
    "accepted_payload_construction",
    "accepted_payload_digest",
    "precleanup_record_construction",
    "precleanup_reread_validation",
]
G2FinalizationSubstage = Literal[
    "raw_token_release",
    "comparison_token_release",
    "covector_token_release",
    "pending_output_construction",
    "output_transfer_prepare",
    "terminal_state_transfer",
    "terminal_covector_transfer",
    "initial_covector_transfer",
    "output_transfer_completion",
    "registry_exit",
    "envelope_construction",
    "accepted_write_confirmation",
    "precleanup_removal_confirmation",
    "accepted_fsync_confirmation",
    "final_inventory_confirmation",
    "accepted_reread_confirmation",
    "pathname_revalidation_confirmation",
    "result_components_capture",
]


class G2SingletonCoordinates(_StrictFrozenJsonModel):
    coordinate_kind: Literal["singleton"]


class G2ForwardStepCoordinates(_StrictFrozenJsonModel):
    coordinate_kind: Literal["forward_step"]
    step_index: StepIndex


class G2CheckpointCoordinates(_StrictFrozenJsonModel):
    coordinate_kind: Literal["checkpoint"]
    checkpoint_ordinal: G2CheckpointOrdinal
    step_index: StepIndex


class _G2SegmentBounds(_StrictFrozenJsonModel):
    segment_ordinal: G2SegmentOrdinal
    segment_left: StepIndex
    segment_right: StepIndex

    @model_validator(mode="after")
    def endpoints_are_ordered(self) -> Self:
        if self.segment_left >= self.segment_right:
            raise ValueError("failure segment endpoints are not ordered")
        return self


class G2SegmentCoordinates(_G2SegmentBounds):
    coordinate_kind: Literal["segment"]


class G2SegmentEndpointCoordinates(_G2SegmentBounds):
    coordinate_kind: Literal["segment_endpoint"]
    endpoint: Literal["left", "right"]
    checkpoint_ordinal: G2CheckpointOrdinal
    step_index: StepIndex

    @model_validator(mode="after")
    def endpoint_is_exact(self) -> Self:
        expected = self.segment_left if self.endpoint == "left" else self.segment_right
        if self.step_index != expected:
            raise ValueError("failure endpoint step differs from the selected endpoint")
        return self


class G2RegenerationStepCoordinates(_G2SegmentBounds):
    coordinate_kind: Literal["regeneration_step"]
    step_index: StepIndex
    regeneration_ordinal: G2RegenerationOrdinal

    @model_validator(mode="after")
    def regeneration_position_is_exact(self) -> Self:
        if (
            not self.segment_left <= self.step_index < self.segment_right
            or self.regeneration_ordinal != self.step_index - self.segment_left
        ):
            raise ValueError("failure regeneration coordinate is inconsistent")
        return self


class G2ReverseStepCoordinates(_G2SegmentBounds):
    coordinate_kind: Literal["reverse_step"]
    step_index: StepIndex
    reverse_ordinal: G2ReverseOrdinal

    @model_validator(mode="after")
    def reverse_position_is_exact(self) -> Self:
        if (
            not self.segment_left <= self.step_index < self.segment_right
            or self.reverse_ordinal != self.segment_right - 1 - self.step_index
        ):
            raise ValueError("failure reverse coordinate is inconsistent")
        return self


class G2SegmentReleaseCoordinates(_G2SegmentBounds):
    coordinate_kind: Literal["segment_release"]
    released_step_index: StepIndex
    release_ordinal: G2ReleaseOrdinal

    @model_validator(mode="after")
    def release_position_is_exact(self) -> Self:
        if (
            not self.segment_left <= self.released_step_index <= self.segment_right
            or self.release_ordinal != self.released_step_index - self.segment_left
        ):
            raise ValueError("failure release coordinate is inconsistent")
        return self


G2FailureCoordinates = Annotated[
    G2SingletonCoordinates
    | G2ForwardStepCoordinates
    | G2CheckpointCoordinates
    | G2SegmentCoordinates
    | G2SegmentEndpointCoordinates
    | G2RegenerationStepCoordinates
    | G2ReverseStepCoordinates
    | G2SegmentReleaseCoordinates,
    Field(discriminator="coordinate_kind"),
]


class G2WriterFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["writer"]
    phase: G2AdjointFailurePhase
    role: G2PrimaryWriterRole
    substage: G2PrimaryWriterSubstage
    position: G2FailurePosition
    coordinates: G2FailureCoordinates

    @model_validator(mode="after")
    def writer_coordinates_are_role_exact(self) -> Self:
        if self.role == "raw":
            if not isinstance(self.coordinates, G2CheckpointCoordinates):
                raise ValueError("raw writer failure requires checkpoint coordinates")
        elif not isinstance(self.coordinates, G2SingletonCoordinates):
            raise ValueError("JSON writer failure requires singleton coordinates")
        return self


class G2LifecycleFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["lifecycle"]
    phase: G2AdjointFailurePhase
    instance: G2RecordLifecycleInstance
    position: G2FailurePosition
    coordinates: G2FailureCoordinates


class G2SetupFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["setup"]
    phase: Literal["scratch_preflight"]
    substage: G2SetupSubstage
    position: G2FailurePosition
    coordinates: G2SingletonCoordinates


class G2ComputationFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["computation"]
    phase: G2AdjointFailurePhase
    substage: G2ComputationSubstage
    position: G2FailurePosition
    last_completed_event_index: G2OperationTraceEventIndex
    last_completed_event: NonblankText
    coordinates: G2FailureCoordinates


class G2FinalizationFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["finalization"]
    phase: Literal["cleanup"]
    substage: G2FinalizationSubstage
    position: G2FailurePosition
    coordinates: G2FailureCoordinates


G2NonresourceFailurePoint = Annotated[
    G2WriterFailurePoint
    | G2LifecycleFailurePoint
    | G2SetupFailurePoint
    | G2ComputationFailurePoint
    | G2FinalizationFailurePoint,
    Field(discriminator="point_kind"),
]


class G2FullAliasSpan(_StrictFrozenJsonModel):
    span_kind: Literal["full"]
    byte_offset: Literal[0]
    byte_length: FourierFieldByteLength


class G2SliceAliasSpan(_StrictFrozenJsonModel):
    span_kind: Literal["slice"]
    chunk_ordinal: G2AliasChunkOrdinal
    byte_offset: G2BufferByteOffset
    byte_length: G2BufferSliceByteLength
    comparison_role: Literal["read_buffer", "observed_buffer", "expected_state"] | None = None


G2AliasSpan = Annotated[
    G2FullAliasSpan | G2SliceAliasSpan,
    Field(discriminator="span_kind"),
]


class G2AliasReleaseOrigin(_StrictFrozenJsonModel):
    cleanup_kind: Literal["alias_release"]
    alias_role: Literal[
        "checkpoint_write_full",
        "checkpoint_write_slice",
        "checkpoint_read_full",
        "checkpoint_read_slice",
        "checkpoint_compare_expected_full",
        "checkpoint_compare_expected_slice",
        "checkpoint_compare_buffer_full",
        "checkpoint_compare_buffer_slice",
    ]
    enclosing_operation: Literal[
        "registered_checkpoint_write",
        "registered_checkpoint_read",
        "registered_checkpoint_compare",
    ]
    release_point: Literal["release_barrier_before", "registry_release", "release_barrier_after"]
    release_ordinal: G2AliasReleaseOrdinal
    span: G2AliasSpan

    @model_validator(mode="after")
    def alias_role_matches_span(self) -> Self:
        is_slice = self.alias_role.endswith("_slice")
        if is_slice != isinstance(self.span, G2SliceAliasSpan):
            raise ValueError("alias cleanup role differs from its span variant")
        if self.enclosing_operation == "registered_checkpoint_write":
            if not self.alias_role.startswith("checkpoint_write_"):
                raise ValueError("write cleanup uses a nonwrite alias role")
        elif self.enclosing_operation == "registered_checkpoint_read":
            if not self.alias_role.startswith("checkpoint_read_"):
                raise ValueError("read cleanup uses a nonread alias role")
        elif not self.alias_role.startswith("checkpoint_compare_"):
            raise ValueError("comparison cleanup uses a noncomparison alias role")
        return self


class G2DescriptorCloseOrigin(_StrictFrozenJsonModel):
    cleanup_kind: Literal["descriptor_close"]
    descriptor_role: Literal[
        "ancestor",
        "requested_parent",
        "scratch_root",
        "qualification_directory",
        "segment_directory",
        "operation_parent",
        "payload_file",
        "audit_ancestor",
        "audit_root",
        "audit_child",
    ]
    device: G2ScratchDeviceId
    inode: G2ScratchInode
    close_ordinal: G2DescriptorCloseOrdinal
    close_point: Literal[
        "ownership_validation",
        "close_barrier_before",
        "os_close",
        "ebadf_validation",
        "close_barrier_after",
    ]


G2CleanupOrigin = Annotated[
    G2AliasReleaseOrigin | G2DescriptorCloseOrigin,
    Field(discriminator="cleanup_kind"),
]


class G2AtomicWriterCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["atomic_writer"]
    role: G2WriterRole
    substage: G2WriterSubstage


class G2CheckpointIoCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["checkpoint_io"]
    operation: Literal[
        "registered_checkpoint_write",
        "registered_checkpoint_read",
        "registered_checkpoint_compare",
    ]
    writer_substage: Literal["write_first", "write_middle", "write_final"] | None = None

    @model_validator(mode="after")
    def write_substage_is_exact(self) -> Self:
        if (self.operation == "registered_checkpoint_write") != (self.writer_substage is not None):
            raise ValueError("checkpoint I/O cleanup writer substage applicability changed")
        return self


class G2LifecycleCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["lifecycle"]
    instance: G2RecordLifecycleInstance


class G2SetupCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["setup"]
    substage: G2SetupSubstage


class G2ComputationCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["computation"]
    substage: G2ComputationSubstage


class G2FinalizationCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["finalization"]
    substage: G2FinalizationSubstage


class G2FailurePreparationCleanupEnclosure(_StrictFrozenJsonModel):
    enclosing_kind: Literal["failure_record_preparation"]
    substage: Literal[
        "forensics_snapshot",
        "failure_model_construction",
        "canonical_serialization",
        "strict_writer_preflight",
    ]


G2CleanupEnclosure = Annotated[
    G2AtomicWriterCleanupEnclosure
    | G2CheckpointIoCleanupEnclosure
    | G2LifecycleCleanupEnclosure
    | G2SetupCleanupEnclosure
    | G2ComputationCleanupEnclosure
    | G2FinalizationCleanupEnclosure
    | G2FailurePreparationCleanupEnclosure,
    Field(discriminator="enclosing_kind"),
]


class G2ResourceCleanupFailurePoint(_StrictFrozenJsonModel):
    point_kind: Literal["resource_cleanup"]
    phase: G2AdjointFailurePhase
    position: Literal["during"]
    enclosing: G2CleanupEnclosure
    origin: G2CleanupOrigin
    coordinates: G2FailureCoordinates


G2FailurePoint = Annotated[
    G2WriterFailurePoint
    | G2LifecycleFailurePoint
    | G2SetupFailurePoint
    | G2ComputationFailurePoint
    | G2FinalizationFailurePoint
    | G2ResourceCleanupFailurePoint,
    Field(discriminator="point_kind"),
]


class G2ForensicDirectoryArtifact(_StrictFrozenJsonModel):
    artifact_kind: Literal["directory"]
    path: ArtifactPath
    device: G2ScratchDeviceId
    inode: G2ScratchInode


class G2ForensicFileArtifact(_StrictFrozenJsonModel):
    artifact_kind: Literal["file"]
    path: ArtifactPath
    content_kind: Literal[
        "raw_checkpoint",
        "checkpoint_manifest",
        "precleanup_record",
        "accepted_record",
    ]
    device: G2ScratchDeviceId
    inode: G2ScratchInode
    byte_length: G2DiskByteCount
    sha256: Sha256Digest


G2ForensicArtifact = Annotated[
    G2ForensicDirectoryArtifact | G2ForensicFileArtifact,
    Field(discriminator="artifact_kind"),
]

G2FailureLifecycleState = Literal[
    "empty_root",
    "empty_segment",
    "raw_prefix",
    "complete_raw",
    "manifest_complete",
    "precleanup_complete",
    "cleanup_suffix",
    "precleanup_manifest_empty",
    "precleanup_segment_empty",
    "precleanup_only",
    "precleanup_and_accepted",
    "accepted_only",
]


def _derive_failure_lifecycle_state(
    artifacts: tuple[G2ForensicArtifact, ...],
    schedule: G2CheckpointSchedule,
    raw_metadata: tuple[G2RawCheckpointMetadata, ...],
    manifest_present: GatePassedFlag,
) -> G2FailureLifecycleState:
    directory: ArtifactPath = "segment-checkpoints"
    manifest_path: ArtifactPath = "segment-checkpoints/checkpoint-manifest.json"
    precleanup: ArtifactPath = "adjoint-precleanup.json"
    accepted: ArtifactPath = "adjoint-result.json"
    raw_paths = tuple(f"segment-checkpoints/state-{step:08d}.c16" for step in schedule.indices)
    present_raw = tuple(item.path for item in raw_metadata)
    observed = {artifact.path for artifact in artifacts}
    if not observed:
        return "empty_root"
    if observed == {directory}:
        return "empty_segment"
    if observed == {accepted}:
        return "accepted_only"
    if observed == {precleanup}:
        return "precleanup_only"
    if observed == {precleanup, accepted}:
        return "precleanup_and_accepted"
    if observed == {precleanup, directory}:
        return "precleanup_segment_empty"
    if observed == {precleanup, directory, manifest_path}:
        return "precleanup_manifest_empty"
    raw_set = set(present_raw)
    base = {directory, *raw_set}
    if observed == base and present_raw == raw_paths[: len(present_raw)]:
        return "complete_raw" if present_raw == raw_paths else "raw_prefix"
    if manifest_present and observed == base | {manifest_path} and present_raw == raw_paths:
        return "manifest_complete"
    if (
        manifest_present
        and observed == base | {manifest_path, precleanup}
        and present_raw == raw_paths
    ):
        return "precleanup_complete"
    if precleanup in observed and directory in observed:
        allowed = {precleanup, directory, *raw_set}
        if manifest_present:
            allowed.add(manifest_path)
        suffix = raw_paths[len(raw_paths) - len(present_raw) :]
        if observed == allowed and present_raw == suffix:
            return "cleanup_suffix"
    raise ValueError("failure forensic inventory is not a phase-valid lifecycle state")


class G2FailureForensics(_StrictFrozenJsonModel):
    root: G2OptimizerScratchDirectory
    schedule: G2CheckpointSchedule
    lifecycle_state: G2FailureLifecycleState
    raw_metadata: tuple[G2RawCheckpointMetadata, ...]
    manifest: G2CheckpointManifest | None = None
    manifest_file_sha256: Sha256Digest | None = None
    artifacts: tuple[G2ForensicArtifact, ...]
    artifact_count: G2ScratchInventoryCount

    @model_validator(mode="after")
    def forensic_inventory_is_exact(self) -> Self:
        paths = tuple(artifact.path for artifact in self.artifacts)
        if (
            self.artifact_count != len(self.artifacts)
            or paths != tuple(sorted(paths))
            or len(set(paths)) != len(paths)
        ):
            raise ValueError("failure forensic artifact inventory is not canonical")
        raw_artifacts = tuple(
            artifact
            for artifact in self.artifacts
            if isinstance(artifact, G2ForensicFileArtifact)
            and artifact.content_kind == "raw_checkpoint"
        )
        if tuple(item.path for item in self.raw_metadata) != tuple(
            artifact.path for artifact in raw_artifacts
        ):
            raise ValueError("failure raw metadata differs from its artifact inventory")
        schedule_positions = {step: ordinal for ordinal, step in enumerate(self.schedule.indices)}
        ordinals: list[int] = []
        for item, artifact in zip(self.raw_metadata, raw_artifacts, strict=True):
            if (
                item.step_index not in schedule_positions
                or item.byte_length != artifact.byte_length
                or item.sha256 != artifact.sha256
            ):
                raise ValueError("failure raw artifact differs from scheduled metadata")
            ordinals.append(schedule_positions[item.step_index])
        if ordinals != sorted(ordinals):
            raise ValueError("failure raw metadata is not in schedule order")
        manifest_artifacts = tuple(
            artifact
            for artifact in self.artifacts
            if isinstance(artifact, G2ForensicFileArtifact)
            and artifact.content_kind == "checkpoint_manifest"
        )
        if (self.manifest is None) != (self.manifest_file_sha256 is None):
            raise ValueError("failure manifest and file digest must coexist")
        if self.manifest is None:
            if manifest_artifacts:
                raise ValueError("failure inventory has an unvalidated manifest")
        else:
            manifest_by_path = {item.path: item for item in self.manifest.checkpoints}
            raw_structure_changed = any(
                item.path not in manifest_by_path
                or item.role != manifest_by_path[item.path].role
                or item.step_index != manifest_by_path[item.path].step_index
                or item.shape != manifest_by_path[item.path].shape
                or item.dtype != manifest_by_path[item.path].dtype
                or item.layout != manifest_by_path[item.path].layout
                or item.storage_format != manifest_by_path[item.path].storage_format
                for item in self.raw_metadata
            )
            if (
                len(manifest_artifacts) != 1
                or manifest_artifacts[0].sha256 != self.manifest_file_sha256
                or self.manifest.digest != self.manifest_file_sha256
                or self.manifest.schedule != self.schedule
                or raw_structure_changed
            ):
                raise ValueError("failure manifest evidence is inconsistent")
        derived_lifecycle = _derive_failure_lifecycle_state(
            self.artifacts,
            self.schedule,
            self.raw_metadata,
            self.manifest is not None,
        )
        if self.lifecycle_state != derived_lifecycle:
            raise ValueError("failure lifecycle state differs from retained artifacts")
        return self


class G2AtomicCleanupSecondary(_StrictFrozenJsonModel):
    secondary_kind: Literal["atomic_cleanup"]
    role: G2WriterRole
    substage: Literal["cleanup_unlink", "cleanup_fsync"]
    position: G2FailurePosition
    exception_kind: NonblankText
    message: NonblankText


class G2DescriptorCleanupSecondary(_StrictFrozenJsonModel):
    secondary_kind: Literal["descriptor_close"]
    origin: G2DescriptorCloseOrigin
    exception_kind: NonblankText
    message: NonblankText


class G2RetainedResourceCleanupSecondary(_StrictFrozenJsonModel):
    secondary_kind: Literal["retained_resource"]
    finalization_substage: G2FinalizationSubstage
    coordinates: G2FailureCoordinates
    exception_kind: NonblankText
    message: NonblankText


class G2LiveAliasCleanupSecondary(_StrictFrozenJsonModel):
    secondary_kind: Literal["live_alias"]
    origin: G2AliasReleaseOrigin
    exception_kind: NonblankText
    message: NonblankText


G2SecondaryFailurePoint = Annotated[
    G2AtomicCleanupSecondary
    | G2DescriptorCleanupSecondary
    | G2RetainedResourceCleanupSecondary
    | G2LiveAliasCleanupSecondary,
    Field(discriminator="secondary_kind"),
]


class G2FailureRecordPreparationWriteFailure(_StrictFrozenJsonModel):
    write_failure_kind: Literal["preparation"]
    substage: Literal[
        "forensics_snapshot",
        "failure_model_construction",
        "canonical_serialization",
        "strict_writer_preflight",
    ]
    position: G2FailurePosition
    exception_kind: NonblankText
    message: NonblankText
    primary_origin: Literal["stage_operation", "resource_cleanup"]
    secondary_failures: tuple[G2SecondaryFailurePoint, ...]


class G2FailureRecordAtomicWriteFailure(_StrictFrozenJsonModel):
    write_failure_kind: Literal["atomic"]
    role: Literal["failure_record"]
    primary_origin: Literal["writer_stage", "resource_cleanup"]
    substage: G2WriterSubstage
    position: G2FailurePosition
    exception_kind: NonblankText
    message: NonblankText
    destination_replaced: GatePassedFlag
    parent_fsync_completed: GatePassedFlag
    secondary_failures: tuple[G2SecondaryFailurePoint, ...]

    @model_validator(mode="after")
    def primary_origin_matches_substage(self) -> Self:
        cleanup_substages = ("cleanup_unlink", "cleanup_fsync")
        if self.primary_origin == "writer_stage" and self.substage in cleanup_substages:
            raise ValueError("failure-record cleanup cannot replace its writer primary")
        if self.primary_origin == "resource_cleanup" and self.substage != "file_close":
            raise ValueError("failure-record descriptor cleanup belongs to file closure")
        return self


G2FailureRecordWriteFailure = Annotated[
    G2FailureRecordPreparationWriteFailure | G2FailureRecordAtomicWriteFailure,
    Field(discriminator="write_failure_kind"),
]


class _G2ScratchAuditBase(_StrictFrozenJsonModel):
    authority: Literal["audit_only"]
    root: G2OptimizerScratchDirectory
    inventory: tuple[ArtifactPath, ...]
    inventory_count: G2ScratchInventoryCount
    durability_proven_after_process_loss: Literal[False]

    @model_validator(mode="after")
    def inventory_is_canonical(self) -> Self:
        if (
            self.inventory_count != len(self.inventory)
            or tuple(sorted(self.inventory)) != self.inventory
        ):
            raise ValueError("scratch audit inventory is not canonical")
        return self


class G2ScratchAuditAccepted(_G2ScratchAuditBase):
    state_kind: Literal["accepted_record"]
    lifecycle: Literal["accepted"]
    accepted_file_sha256: Sha256Digest
    payload_sha256: Sha256Digest
    covector_kind: Literal["objective_enstrophy", "calibration_probe"]
    terminal_enstrophy: MeasuredEnstrophy


class G2ScratchAuditPrecleanup(_G2ScratchAuditBase):
    state_kind: Literal["precleanup_or_partial_cleanup"]
    lifecycle: Literal["precleanup"]
    precleanup_file_sha256: Sha256Digest
    payload_sha256: Sha256Digest
    covector_kind: Literal["objective_enstrophy", "calibration_probe"]
    terminal_enstrophy: MeasuredEnstrophy


class G2ScratchAuditAcceptedAndPrecleanup(_G2ScratchAuditBase):
    state_kind: Literal["accepted_and_precleanup"]
    lifecycle: Literal["accepted_with_precleanup"]
    accepted_file_sha256: Sha256Digest
    precleanup_file_sha256: Sha256Digest
    payload_sha256: Sha256Digest
    covector_kind: Literal["objective_enstrophy", "calibration_probe"]
    terminal_enstrophy: MeasuredEnstrophy


class G2ScratchAuditFailure(_G2ScratchAuditBase):
    state_kind: Literal["typed_failure"]
    lifecycle: Literal["failed"]
    failure_file_sha256: Sha256Digest
    failure_kind: Literal["deterministic", "operational"]
    phase: G2AdjointFailurePhase
    failure_point: G2FailurePoint
    failure_forensics: G2FailureForensics
    secondary_failures: tuple[G2SecondaryFailurePoint, ...]

    @model_validator(mode="after")
    def failure_evidence_is_phase_exact(self) -> Self:
        if self.failure_point.phase != self.phase:
            raise ValueError("scratch audit failure phase differs from its strict point")
        return self


class G2ScratchAuditInvalid(_G2ScratchAuditBase):
    state_kind: Literal["invalid_or_incomplete"]
    lifecycle: Literal["invalid"]
    reason: NonblankText


G2ScratchAuditResult = Annotated[
    G2ScratchAuditAccepted
    | G2ScratchAuditPrecleanup
    | G2ScratchAuditAcceptedAndPrecleanup
    | G2ScratchAuditFailure
    | G2ScratchAuditInvalid,
    Field(discriminator="state_kind"),
]


class G2ScratchAuditRequest(_StrictFrozenJsonModel):
    request_kind: Literal["scratch_audit"]
    root: G2OptimizerScratchDirectory


class G2StateOnlyRequest(_TransientArrayModel):
    request_kind: Literal["state_only"]
    trajectory_context: G2TrajectoryContext
    optimized_initial_field_id: G2OptimizerFieldId
    optimized_initial_field: G2OptimizerFourierField

    @model_validator(mode="after")
    def initial_shape_matches_context(self) -> Self:
        _require_field_shape(self.optimized_initial_field, self.trajectory_context.grid_size)
        return self


class G2StateTangentRequest(_TransientArrayModel):
    request_kind: Literal["state_tangent"]
    trajectory_context: G2TrajectoryContext
    optimized_initial_field_id: G2OptimizerFieldId
    tangent_field_id: G2OptimizerFieldId
    optimized_initial_field: G2OptimizerFourierField
    initial_tangent: G2OptimizerFourierField

    @model_validator(mode="after")
    def fields_match_context(self) -> Self:
        if self.optimized_initial_field_id == self.tangent_field_id:
            raise ValueError("state and tangent field identities must differ")
        _require_field_shape(self.optimized_initial_field, self.trajectory_context.grid_size)
        _require_field_shape(self.initial_tangent, self.trajectory_context.grid_size)
        return self


class G2ObjectiveAdjointRequest(_TransientArrayModel):
    request_kind: Literal["checkpointed_adjoint"]
    covector_kind: Literal["objective_enstrophy"]
    trajectory_context: G2TrajectoryContext
    optimized_initial_field_id: G2OptimizerFieldId
    optimized_initial_field: G2OptimizerFourierField
    target_enstrophy: G2OptimizerTargetEnstrophy
    structure_tolerance: G2OptimizerStructureTolerance
    checkpoint_policy: G2CheckpointPolicy
    scratch_directory: G2OptimizerScratchDirectory

    @model_validator(mode="after")
    def initial_shape_matches_context(self) -> Self:
        _require_field_shape(self.optimized_initial_field, self.trajectory_context.grid_size)
        return self


class G2CalibrationAdjointRequest(_TransientArrayModel):
    request_kind: Literal["checkpointed_adjoint"]
    covector_kind: Literal["calibration_probe"]
    trajectory_context: G2TrajectoryContext
    optimized_initial_field_id: G2OptimizerFieldId
    optimized_initial_field: G2OptimizerFourierField
    terminal_probe_id: G2OptimizerFieldId
    terminal_probe_fixture_sha256: Sha256Digest
    terminal_probe: G2OptimizerFourierField
    structure_tolerance: G2OptimizerStructureTolerance
    checkpoint_policy: G2CheckpointPolicy
    scratch_directory: G2OptimizerScratchDirectory

    @model_validator(mode="after")
    def fields_match_context(self) -> Self:
        if self.optimized_initial_field_id == self.terminal_probe_id:
            raise ValueError("state and terminal probe identities must differ")
        _require_field_shape(self.optimized_initial_field, self.trajectory_context.grid_size)
        _require_field_shape(self.terminal_probe, self.trajectory_context.grid_size)
        if _field_digest(self.terminal_probe) != self.terminal_probe_fixture_sha256:
            raise ValueError("terminal calibration probe does not match its registered identity")
        return self


G2CheckpointedAdjointRequest = Annotated[
    G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest,
    Field(discriminator="covector_kind"),
]


class G2StateOnlyResult(_TransientArrayModel):
    result_kind: Literal["state_only"]
    request: G2StateOnlyRequest
    accepted_initial_state: G2OptimizerFourierField
    terminal_state: G2OptimizerFourierField
    objective: G2ObjectiveEvaluationRecord
    operation_trace: G2PerCallOperationTrace
    job_ledger: G2JobCallLedger

    @model_validator(mode="after")
    def result_binds_trajectory_and_objective(self) -> Self:
        context = self.request.trajectory_context
        operators = SpectralOperators(context.integration_config)
        expected = (
            _field_digest(self.request.optimized_initial_field),
            context.digest,
            _field_digest(self.terminal_state),
            context.step_count,
            context.step_count * context.time_step,
            _direct_enstrophy(operators, self.terminal_state.as_array()),
        )
        observed = (
            self.objective.optimized_initial_sha256,
            self.objective.trajectory_context_sha256,
            self.objective.terminal_state_sha256,
            self.objective.terminal_step,
            self.objective.terminal_time,
            self.objective.terminal_enstrophy,
        )
        if observed != expected or self.operation_trace.call_kind != "state_only":
            raise ValueError("state-only result does not bind its exact trajectory")
        return self


class G2StateTangentResult(_TransientArrayModel):
    result_kind: Literal["state_tangent"]
    request: G2StateTangentRequest
    accepted_initial_state: G2OptimizerFourierField
    accepted_initial_tangent: G2OptimizerFourierField
    terminal_state: G2OptimizerFourierField
    terminal_tangent: G2OptimizerFourierField
    operation_trace: G2PerCallOperationTrace
    job_ledger: G2JobCallLedger

    @model_validator(mode="after")
    def result_binds_request(self) -> Self:
        if self.operation_trace.call_kind != "state_tangent":
            raise ValueError("state-tangent result has the wrong call trace")
        for field in (
            self.accepted_initial_state,
            self.accepted_initial_tangent,
            self.terminal_state,
            self.terminal_tangent,
        ):
            _require_field_shape(field, self.request.trajectory_context.grid_size)
        return self


class G2AcceptedAdjointPayload(_StrictFrozenJsonModel):
    covector_kind: Literal["objective_enstrophy", "calibration_probe"]
    trajectory_context: G2TrajectoryContext
    target_enstrophy: G2OptimizerTargetEnstrophy | None
    optimized_initial_sha256: Sha256Digest
    accepted_initial_sha256: Sha256Digest
    terminal_state_sha256: Sha256Digest
    objective: G2ObjectiveEvaluationRecord
    terminal_covector_sha256: Sha256Digest
    initial_covector_sha256: Sha256Digest
    initial_covector_role: Literal["terminal_enstrophy_gradient", "calibration_initial_covector"]
    objective_gradient: GatePassedFlag
    retained_manifest_sha256: Sha256Digest
    checkpoint_schedule: G2CheckpointSchedule
    operation_trace: G2PerCallOperationTrace
    job_ledger: G2JobCallLedger
    storage: G2StorageEvidence
    reverse_steps: tuple[G2ReverseStepDigest, ...]
    scratch: G2ScratchEvidence

    @model_validator(mode="after")
    def complete_payload_is_self_consistent(self) -> Self:
        schedule = self.checkpoint_schedule
        allocations = self.operation_trace.allocations
        expected_allocations = G2AllocationEvidence(
            accepted_state=schedule.step_count + 1,
            checkpoint_load=schedule.checkpoint_count - 1,
            regenerated_state=schedule.step_count,
            comparison_chunk=1,
            terminal_state_snapshot=1,
            terminal_tangent_snapshot=0,
            accepted_initial_replay=1,
            initial_adjoint_covector_snapshot=1,
            raw_checkpoint_file=schedule.checkpoint_count,
        )
        expected_reverse_steps = tuple(range(schedule.step_count - 1, -1, -1))
        if (
            self.trajectory_context.digest != self.objective.trajectory_context_sha256
            or self.operation_trace.call_kind != "checkpointed_adjoint"
            or allocations != expected_allocations
            or tuple(item.step_index for item in self.reverse_steps) != expected_reverse_steps
            or self.storage.field_bytes != schedule.field_bytes
            or self.storage.comparison_chunk_bytes != schedule.comparison_chunk_bytes
            or self.storage.checkpoint_file_count != schedule.checkpoint_count
            or self.storage.checkpoint_disk_bytes != schedule.checkpoint_disk_bytes
            or self.storage.maximum_live_accepted_states != schedule.checkpoint_stride + 1
            or self.storage.historical_ceiling_bytes != schedule.historical_ceiling_bytes
            or self.scratch.inventory != ("adjoint-result.json",)
        ):
            raise ValueError("accepted adjoint payload is not complete and source-derived")
        return self


class G2AcceptedAdjointEnvelope(_StrictFrozenJsonModel):
    lifecycle: Literal["accepted"]
    payload: G2AcceptedAdjointPayload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_is_exact(self) -> Self:
        expected = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.payload_sha256 != expected:
            raise ValueError("accepted adjoint payload digest changed")
        return self


class G2PrecleanupAdjointRecord(_StrictFrozenJsonModel):
    lifecycle: Literal["precleanup"]
    payload: G2AcceptedAdjointPayload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_is_exact(self) -> Self:
        expected = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.payload_sha256 != expected:
            raise ValueError("precleanup adjoint payload digest changed")
        return self


class G2AdjointCapability:
    __slots__ = ()


class _G2AdjointResultBase(_TransientArrayModel):
    terminal_state: G2OptimizerFourierField
    terminal_covector: G2OptimizerFourierField
    initial_covector: G2OptimizerFourierField
    objective: G2ObjectiveEvaluationRecord
    checkpoint_manifest: G2CheckpointManifest
    operation_trace: G2PerCallOperationTrace
    storage: G2StorageEvidence
    reverse_steps: tuple[G2ReverseStepDigest, ...]
    accepted_envelope: G2AcceptedAdjointEnvelope
    accepted_file_sha256: Sha256Digest
    capability: G2AdjointCapability = Field(exclude=True, repr=False)

    def _validate_common(
        self, request: G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest
    ) -> None:
        context = request.trajectory_context
        payload = self.accepted_envelope.payload
        accepted_initial = _canonical_field(
            SpectralOperators(context.integration_config).project(
                request.optimized_initial_field.as_array()
            )
        )
        expected_file_sha = sha256(
            self.accepted_envelope.model_dump_json().encode("utf-8")
        ).hexdigest()
        if self.accepted_file_sha256 != expected_file_sha:
            raise ValueError("accepted adjoint file digest changed")
        if (
            payload.trajectory_context != context
            or payload.optimized_initial_sha256 != _field_digest(request.optimized_initial_field)
            or payload.accepted_initial_sha256
            != sha256(memoryview(accepted_initial).cast("B")).hexdigest()
            or payload.terminal_state_sha256 != _field_digest(self.terminal_state)
            or payload.terminal_covector_sha256 != _field_digest(self.terminal_covector)
            or payload.initial_covector_sha256 != _field_digest(self.initial_covector)
            or payload.retained_manifest_sha256 != self.checkpoint_manifest.digest
            or payload.checkpoint_schedule != self.checkpoint_manifest.schedule
            or payload.operation_trace != self.operation_trace
            or payload.storage != self.storage
            or payload.reverse_steps != self.reverse_steps
            or payload.objective != self.objective
            or self.operation_trace.call_kind != "checkpointed_adjoint"
        ):
            raise ValueError("accepted adjoint result does not bind its retained payload")
        expected_objective = G2ObjectiveEvaluationRecord(
            record_kind="terminal_enstrophy_objective",
            optimized_initial_sha256=_field_digest(request.optimized_initial_field),
            trajectory_context_sha256=context.digest,
            terminal_state_sha256=_field_digest(self.terminal_state),
            terminal_step=context.step_count,
            terminal_time=context.step_count * context.time_step,
            terminal_enstrophy=_direct_enstrophy(
                SpectralOperators(context.integration_config),
                self.terminal_state.as_array(),
            ),
        )
        if self.objective != expected_objective:
            raise ValueError("accepted adjoint objective does not reconstruct")


class G2ObjectiveAdjointResult(_G2AdjointResultBase):
    result_kind: Literal["checkpointed_adjoint"]
    covector_kind: Literal["objective_enstrophy"]
    request: G2ObjectiveAdjointRequest

    @model_validator(mode="after")
    def objective_result_is_exact(self) -> Self:
        self._validate_common(self.request)
        payload = self.accepted_envelope.payload
        if (
            payload.covector_kind != "objective_enstrophy"
            or payload.target_enstrophy != self.request.target_enstrophy
            or payload.initial_covector_role != "terminal_enstrophy_gradient"
            or not payload.objective_gradient
        ):
            raise ValueError("objective adjoint result lost its gradient role")
        operators = SpectralOperators(self.request.trajectory_context.integration_config)
        expected_terminal_covector = _canonical_field(
            operators.project(
                operators.wave_number_squared * operators.project(self.terminal_state.as_array())
            )
        )
        if not _same_field_bytes(self.terminal_covector, expected_terminal_covector):
            raise ValueError("objective terminal covector does not reconstruct")
        return self


class G2CalibrationAdjointResult(_G2AdjointResultBase):
    result_kind: Literal["checkpointed_adjoint"]
    covector_kind: Literal["calibration_probe"]
    request: G2CalibrationAdjointRequest

    @model_validator(mode="after")
    def calibration_result_is_exact(self) -> Self:
        self._validate_common(self.request)
        payload = self.accepted_envelope.payload
        if (
            payload.covector_kind != "calibration_probe"
            or payload.target_enstrophy is not None
            or payload.initial_covector_role != "calibration_initial_covector"
            or payload.objective_gradient
            or _field_digest(self.terminal_covector) != self.request.terminal_probe_fixture_sha256
        ):
            raise ValueError("calibration adjoint result lost its probe role")
        return self


G2CheckpointedAdjointResult = Annotated[
    G2ObjectiveAdjointResult | G2CalibrationAdjointResult,
    Field(discriminator="covector_kind"),
]


class G2OptimizerFixedEnstrophyGeometryRequest(_TransientArrayModel):
    request_kind: Literal["optimizer_fixed_enstrophy_geometry"]
    adjoint_result: G2ObjectiveAdjointResult
    metric: G2ProductionH1Metric
    structure_tolerance: G2OptimizerStructureTolerance


class G2OptimizerFixedEnstrophyGeometryResult(_TransientArrayModel):
    result_kind: Literal["optimizer_fixed_enstrophy_geometry"]
    request: G2OptimizerFixedEnstrophyGeometryRequest
    diagnostic_geometry: G2FixedEnstrophyGeometryResult

    @model_validator(mode="after")
    def geometry_uses_only_bound_optimizer_inputs(self) -> Self:
        adjoint = self.request.adjoint_result
        diagnostic = self.diagnostic_geometry.request
        if (
            diagnostic.base_field.to_bytes()
            != freeze_optimizer_fourier_field(
                _canonical_field(
                    SpectralOperators(
                        adjoint.request.trajectory_context.integration_config
                    ).project(adjoint.request.optimized_initial_field.as_array())
                )
            ).to_bytes()
            or diagnostic.l2_covector.to_bytes() != adjoint.initial_covector.to_bytes()
            or diagnostic.target_enstrophy != adjoint.request.target_enstrophy
            or diagnostic.length_scale != self.request.metric.length_scale
            or diagnostic.structure_tolerance != self.request.structure_tolerance
        ):
            raise ValueError("optimizer geometry changed its capability-bound inputs")
        return self


_COMPUTATION_PHASES: dict[G2ComputationSubstage, G2AdjointFailurePhase] = {
    **{
        cast(G2ComputationSubstage, stage): "initial_validation"
        for stage in (
            "accepted_state_projection",
            "accepted_state_registration",
            "accepted_state_structure",
            "accepted_initial_digest",
            "initial_enstrophy_validation",
            "step_zero_metadata",
            "step_zero_raw_registration",
        )
    },
    **{
        cast(G2ComputationSubstage, stage): "forward_step_write"
        for stage in (
            "forward_integrator_step",
            "forward_state_registration_replace",
            "forward_checkpoint_metadata",
            "forward_raw_registration",
        )
    },
    **{
        cast(G2ComputationSubstage, stage): "terminal_validation"
        for stage in (
            "terminal_state_structure",
            "terminal_state_digest",
            "objective_record_construction",
            "terminal_covector_construction",
            "terminal_covector_registration",
            "terminal_covector_digest",
            "terminal_covector_snapshot",
            "terminal_covector_output_registration",
            "accepted_state_release",
        )
    },
    **{
        cast(G2ComputationSubstage, stage): "manifest_endpoint_validation"
        for stage in (
            "manifest_construction",
            "manifest_reread_validation",
            "checkpoint_inventory_validation",
            "checkpoint_registry_validation",
            "comparison_buffer_construction",
            "comparison_registration",
            "accepted_replay_projection",
            "accepted_replay_registration",
            "accepted_replay_digest_validation",
            "checkpoint_zero_comparison",
            "accepted_replay_release",
            "segment_history_empty_validation",
            "segment_manifest_validation",
            "checkpoint_load_allocation",
            "checkpoint_load_registration",
            "checkpoint_left_read_validation",
            "checkpoint_right_comparison_validation",
            "post_segment_inventory_validation",
            "final_segment_history_empty_validation",
        )
    },
    "regenerated_integrator_step": "segment_regeneration",
    "regenerated_state_registration": "segment_regeneration",
    **{
        cast(G2ComputationSubstage, stage): "adjoint_step"
        for stage in (
            "incoming_covector_digest",
            "adjoint_integrator_step",
            "recomputed_endpoint_canonicalization",
            "recomputed_endpoint_byte_equality",
            "initial_covector_canonicalization",
            "covector_registration_replace",
            "reverse_digest_record",
            "segment_token_release",
        )
    },
    **{
        cast(G2ComputationSubstage, stage): "result_durability"
        for stage in (
            "initial_covector_structure",
            "initial_covector_digest",
            "initial_covector_snapshot",
            "initial_covector_output_registration",
            "terminal_snapshot_allocation",
            "terminal_reload_registration",
            "terminal_checkpoint_read_validation",
            "terminal_snapshot_freeze",
            "terminal_output_registration",
            "terminal_physical_overlap",
            "terminal_reload_release",
            "operation_trace_finalize",
            "storage_evidence",
            "accepted_payload_construction",
            "accepted_payload_digest",
            "precleanup_record_construction",
            "precleanup_reread_validation",
        )
    },
}

_FORWARD_COORDINATE_STAGES = {
    "forward_integrator_step",
    "forward_state_registration_replace",
}
_CHECKPOINT_COORDINATE_STAGES = {
    "step_zero_metadata",
    "step_zero_raw_registration",
    "forward_checkpoint_metadata",
    "forward_raw_registration",
    "checkpoint_zero_comparison",
    "terminal_checkpoint_read_validation",
}
_SEGMENT_COORDINATE_STAGES = {
    "segment_history_empty_validation",
    "segment_manifest_validation",
    "post_segment_inventory_validation",
}
_LEFT_ENDPOINT_STAGES = {
    "checkpoint_load_allocation",
    "checkpoint_load_registration",
    "checkpoint_left_read_validation",
}


def _validate_coordinates_against_schedule(
    coordinates: G2FailureCoordinates,
    schedule: G2CheckpointSchedule,
) -> None:
    if isinstance(coordinates, G2SingletonCoordinates):
        return
    if isinstance(coordinates, G2ForwardStepCoordinates):
        if not 1 <= coordinates.step_index <= schedule.step_count:
            raise ValueError("failure forward step is outside the schedule")
        return
    if isinstance(coordinates, G2CheckpointCoordinates):
        if (
            coordinates.checkpoint_ordinal >= len(schedule.indices)
            or schedule.indices[coordinates.checkpoint_ordinal] != coordinates.step_index
        ):
            raise ValueError("failure checkpoint coordinate differs from the schedule")
        return
    if coordinates.segment_ordinal >= len(schedule.indices) - 1 or (
        coordinates.segment_left,
        coordinates.segment_right,
    ) != (
        schedule.indices[coordinates.segment_ordinal],
        schedule.indices[coordinates.segment_ordinal + 1],
    ):
        raise ValueError("failure segment coordinate differs from the schedule")
    if isinstance(coordinates, G2SegmentEndpointCoordinates):
        expected_ordinal = coordinates.segment_ordinal + int(coordinates.endpoint == "right")
        if coordinates.checkpoint_ordinal != expected_ordinal:
            raise ValueError("failure endpoint ordinal differs from the schedule")


def _expected_computation_coordinate_kind(stage: G2ComputationSubstage) -> str:
    if stage in _FORWARD_COORDINATE_STAGES:
        return "forward_step"
    if stage in _CHECKPOINT_COORDINATE_STAGES:
        return "checkpoint"
    if stage in _SEGMENT_COORDINATE_STAGES:
        return "segment"
    if stage in _LEFT_ENDPOINT_STAGES or stage == "checkpoint_right_comparison_validation":
        return "segment_endpoint"
    if stage in {"regenerated_integrator_step", "regenerated_state_registration"}:
        return "regeneration_step"
    if _COMPUTATION_PHASES[stage] == "adjoint_step":
        return "segment_release" if stage == "segment_token_release" else "reverse_step"
    return "singleton"


def _validate_failure_point(
    point: G2FailurePoint,
    schedule: G2CheckpointSchedule,
) -> None:
    _validate_coordinates_against_schedule(point.coordinates, schedule)
    if isinstance(point, G2WriterFailurePoint):
        if point.role == "raw":
            coordinates = point.coordinates
            if not isinstance(coordinates, G2CheckpointCoordinates):
                raise ValueError("raw writer coordinates are not checkpoint coordinates")
            expected_phase: G2AdjointFailurePhase = (
                "initial_validation"
                if coordinates.checkpoint_ordinal == 0
                else "forward_step_write"
            )
        elif point.role == "manifest":
            expected_phase = "manifest_endpoint_validation"
        elif point.role == "precleanup":
            expected_phase = "result_durability"
        else:
            expected_phase = "cleanup"
        if point.phase != expected_phase:
            raise ValueError("writer failure phase differs from its role and coordinates")
        return
    if isinstance(point, G2LifecycleFailurePoint):
        expected_phase = (
            "initial_validation"
            if point.instance in {"segment_mkdir", "segment_root_fsync", "segment_open_identity"}
            else "cleanup"
        )
        expected_kind = (
            "checkpoint"
            if point.instance
            in {
                "checkpoint_unlink_first",
                "checkpoint_unlink_interior",
                "checkpoint_unlink_last",
            }
            else "singleton"
        )
        if point.phase != expected_phase or point.coordinates.coordinate_kind != expected_kind:
            raise ValueError("lifecycle failure point is not phase/coordinate exact")
        if isinstance(point.coordinates, G2CheckpointCoordinates):
            last = len(schedule.indices) - 1
            ordinal = point.coordinates.checkpoint_ordinal
            if (
                (point.instance == "checkpoint_unlink_first" and ordinal != 0)
                or (point.instance == "checkpoint_unlink_last" and ordinal != last)
                or (point.instance == "checkpoint_unlink_interior" and not 0 < ordinal < last)
            ):
                raise ValueError("checkpoint cleanup instance differs from its ordinal")
        return
    if isinstance(point, G2SetupFailurePoint):
        return
    if isinstance(point, G2ComputationFailurePoint):
        if point.phase != _COMPUTATION_PHASES[
            point.substage
        ] or point.coordinates.coordinate_kind != _expected_computation_coordinate_kind(
            point.substage
        ):
            raise ValueError("computation failure point is not phase/coordinate exact")
        coordinates = point.coordinates
        if isinstance(coordinates, G2CheckpointCoordinates):
            ordinal = coordinates.checkpoint_ordinal
            last = len(schedule.indices) - 1
            if (
                point.substage
                in {
                    "step_zero_metadata",
                    "step_zero_raw_registration",
                    "checkpoint_zero_comparison",
                }
                and ordinal != 0
            ):
                raise ValueError("zero-checkpoint substage requires checkpoint zero")
            if (
                point.substage
                in {
                    "forward_checkpoint_metadata",
                    "forward_raw_registration",
                }
                and ordinal == 0
            ):
                raise ValueError("forward checkpoint substage requires a positive checkpoint")
            if point.substage == "terminal_checkpoint_read_validation" and ordinal != last:
                raise ValueError("terminal checkpoint substage requires the last checkpoint")
        if isinstance(coordinates, G2SegmentEndpointCoordinates):
            expected_endpoint = (
                "right" if point.substage == "checkpoint_right_comparison_validation" else "left"
            )
            if coordinates.endpoint != expected_endpoint:
                raise ValueError("checkpoint endpoint substage uses the wrong endpoint")
        return
    if isinstance(point, G2FinalizationFailurePoint):
        expected_kind = "checkpoint" if point.substage == "raw_token_release" else "singleton"
        if point.coordinates.coordinate_kind != expected_kind:
            raise ValueError("finalization point uses the wrong coordinates")
        return
    enclosure = point.enclosing
    if isinstance(enclosure, G2ComputationCleanupEnclosure):
        expected_kind = _expected_computation_coordinate_kind(enclosure.substage)
    elif isinstance(enclosure, G2FinalizationCleanupEnclosure):
        expected_kind = "checkpoint" if enclosure.substage == "raw_token_release" else "singleton"
    elif isinstance(enclosure, G2LifecycleCleanupEnclosure):
        expected_kind = (
            "checkpoint" if enclosure.instance.startswith("checkpoint_unlink_") else "singleton"
        )
    elif isinstance(enclosure, G2CheckpointIoCleanupEnclosure):
        expected_kind = "checkpoint"
    else:
        expected_kind = "singleton"
    if point.coordinates.coordinate_kind != expected_kind:
        raise ValueError("resource cleanup point uses the wrong enclosing coordinates")


class _G2AdjointFailureBase(_StrictFrozenJsonModel):
    phase: G2AdjointFailurePhase
    failure_point: G2FailurePoint
    failure_forensics: G2FailureForensics
    message: NonblankText
    secondary_failures: tuple[G2SecondaryFailurePoint, ...] = ()
    operation_trace: G2PartialOperationTrace
    progress: G2AdjointFailureProgress
    job_ledger: G2JobCallLedger

    @model_validator(mode="after")
    def progress_matches_observed_trace(self) -> Self:
        if (
            self.progress.forward_step != self.operation_trace.forward_steps
            or self.phase != self.failure_point.phase
        ):
            raise ValueError("failure progress differs from its observed operation trace")
        _validate_failure_point(self.failure_point, self.failure_forensics.schedule)
        return self


class G2DeterministicAdjointFailure(_G2AdjointFailureBase):
    lifecycle: Literal["failed"]
    failure_kind: Literal["deterministic"]


class G2OperationalAdjointFailure(_G2AdjointFailureBase):
    lifecycle: Literal["failed"]
    failure_kind: Literal["operational"]


G2AdjointFailure = Annotated[
    G2DeterministicAdjointFailure | G2OperationalAdjointFailure,
    Field(discriminator="failure_kind"),
]
