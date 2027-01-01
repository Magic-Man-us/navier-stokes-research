from __future__ import annotations

from hashlib import sha256
from math import sqrt
from typing import TYPE_CHECKING

import numpy as np

from ns_persistence.g2_optimizer_models import (
    G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
    G2FixedEnstrophyGeometryRequest,
    G2FixedEnstrophyGeometryResult,
    G2ObjectiveAdjointResult,
    G2OptimizerFixedEnstrophyGeometryRequest,
    G2OptimizerFixedEnstrophyGeometryResult,
    G2ResolutionTransferRequest,
    G2ResolutionTransferResult,
    G2RetractionRequest,
    G2RetractionResult,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    FourierModeIndexVector,
    FourierVelocityCoefficient,
    FourierVelocityField,
    G2OptimizerDiagnosticLengthScale,
    G2OptimizerRawScalar,
    G2OptimizerRelativeError,
    G2OptimizerRelativeTolerance,
    G2OptimizerStructureTolerance,
    G2OptimizerTargetEnstrophy,
    GatePassedFlag,
    GridSize,
    MeasuredEnstrophy,
    freeze_optimizer_fourier_field,
    require_g2_optimizer_structure_tolerance,
)

if TYPE_CHECKING:
    from ns_persistence.g2_optimizer_evaluator import G2OptimizerEvaluatorContext

COMPLEX_DTYPE = np.dtype("<c16")
type _ProjectedH1Fields = tuple[
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
]


def _canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=COMPLEX_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _relative_error(
    left: G2OptimizerRawScalar,
    right: G2OptimizerRawScalar,
) -> G2OptimizerRelativeError:
    return abs(left - right) / max(
        abs(left),
        abs(right),
        G2_OPTIMIZER_RELATIVE_DENOMINATOR_FLOOR,
    )


def _is_positive_zero(coefficients: FourierVelocityCoefficient) -> GatePassedFlag:
    contiguous = np.ascontiguousarray(coefficients, dtype=COMPLEX_DTYPE)
    return contiguous.tobytes(order="C") == np.zeros_like(contiguous).tobytes(order="C")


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


def enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> MeasuredEnstrophy:
    curl = operators.curl_hat(operators.project(field))
    return 0.5 * operators.energy_inner_product(curl, curl)


def _direct_enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> MeasuredEnstrophy:
    curl = operators.curl_hat(field)
    return 0.5 * operators.energy_inner_product(curl, curl)


def terminal_enstrophy_covector(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> FourierVelocityField:
    projected = operators.project(field)
    return _canonical_field(operators.project(operators.wave_number_squared * projected))


def h1_riesz_inverse(
    operators: SpectralOperators,
    covector: FourierVelocityField,
    length_scale: G2OptimizerDiagnosticLengthScale,
) -> FourierVelocityField:
    multiplier = 1.0 + length_scale**2 * operators.wave_number_squared
    return _canonical_field(operators.project(covector) / multiplier)


def h1_apply(
    operators: SpectralOperators,
    field: FourierVelocityField,
    length_scale: G2OptimizerDiagnosticLengthScale,
) -> FourierVelocityField:
    multiplier = 1.0 + length_scale**2 * operators.wave_number_squared
    return _canonical_field(operators.project(multiplier * operators.project(field)))


def retraction_derivative(
    operators: SpectralOperators,
    base: FourierVelocityField,
    direction: FourierVelocityField,
    target_enstrophy: G2OptimizerTargetEnstrophy,
    structure_tolerance: G2OptimizerStructureTolerance,
) -> FourierVelocityField:
    require_g2_optimizer_structure_tolerance(structure_tolerance)
    projected_base = operators.project(base)
    projected_direction = operators.project(direction)
    return _retraction_derivative_from_projected(
        operators,
        projected_base,
        projected_direction,
        target_enstrophy,
        structure_tolerance,
    )


def _retraction_derivative_from_projected(
    operators: SpectralOperators,
    projected_base: FourierVelocityField,
    projected_direction: FourierVelocityField,
    target_enstrophy: G2OptimizerTargetEnstrophy,
    structure_tolerance: G2OptimizerRelativeTolerance,
) -> FourierVelocityField:
    normal = terminal_enstrophy_covector(operators, projected_base)
    base_enstrophy = enstrophy(operators, projected_base)
    if not np.isfinite(base_enstrophy) or base_enstrophy <= 0.0:
        raise ValueError("retraction derivative requires positive finite base enstrophy")
    if _relative_error(base_enstrophy, target_enstrophy) > structure_tolerance:
        raise ValueError("retraction derivative base is not on the requested manifold")
    coefficient = operators.energy_inner_product(normal, projected_direction) / (
        2.0 * base_enstrophy
    )
    scale = sqrt(target_enstrophy / base_enstrophy)
    return _canonical_field(
        scale * operators.project(projected_direction - coefficient * projected_base)
    )


def _projected_h1_tangent(
    operators: SpectralOperators,
    projected_base: FourierVelocityField,
    projected_covector: FourierVelocityField,
    request: G2FixedEnstrophyGeometryRequest,
) -> _ProjectedH1Fields:
    normal = _canonical_field(operators.project(operators.wave_number_squared * projected_base))
    multiplier = 1.0 + request.length_scale**2 * operators.wave_number_squared
    riesz_covector = _canonical_field(projected_covector / multiplier)
    riesz_normal = _canonical_field(normal / multiplier)
    denominator = operators.energy_inner_product(normal, riesz_normal)
    if not np.isfinite(denominator) or denominator <= 0.0:
        raise ValueError("H1 normal has a nonpositive metric norm")
    gamma = operators.energy_inner_product(normal, riesz_covector) / denominator
    tangent = _canonical_field(operators.project(riesz_covector - gamma * riesz_normal))
    derivative = retraction_derivative(
        operators,
        projected_base,
        tangent,
        request.target_enstrophy,
        request.structure_tolerance,
    )
    return normal, riesz_covector, riesz_normal, tangent, derivative


def evaluate_fixed_enstrophy_geometry(
    operators: SpectralOperators,
    request: G2FixedEnstrophyGeometryRequest,
) -> G2FixedEnstrophyGeometryResult:
    projected_base = operators.project(request.base_field.as_array())
    projected_covector = operators.project(request.l2_covector.as_array())
    _require_structure(operators, projected_base, request.structure_tolerance)
    _require_structure(operators, projected_covector, request.structure_tolerance)
    base_enstrophy = enstrophy(operators, projected_base)
    if _relative_error(base_enstrophy, request.target_enstrophy) > request.structure_tolerance:
        raise ValueError("geometry base field is not on the requested enstrophy manifold")
    normal, riesz_covector, riesz_normal, tangent, derivative = _projected_h1_tangent(
        operators,
        projected_base,
        projected_covector,
        request,
    )
    for field in (normal, riesz_covector, riesz_normal, tangent, derivative):
        _require_structure(operators, field, request.structure_tolerance)
    return G2FixedEnstrophyGeometryResult(
        result_kind="fixed_enstrophy_geometry",
        request=request,
        operator_config=operators.config,
        terminal_covector=freeze_optimizer_fourier_field(normal),
        riesz_covector=freeze_optimizer_fourier_field(riesz_covector),
        riesz_normal=freeze_optimizer_fourier_field(riesz_normal),
        projected_tangent=freeze_optimizer_fourier_field(tangent),
        retraction_tangent=freeze_optimizer_fourier_field(derivative),
    )


def evaluate_optimizer_fixed_enstrophy_geometry(
    context: G2OptimizerEvaluatorContext,
    request: G2OptimizerFixedEnstrophyGeometryRequest,
) -> G2OptimizerFixedEnstrophyGeometryResult:
    retained = request.adjoint_result
    validated = G2ObjectiveAdjointResult(
        result_kind=retained.result_kind,
        covector_kind=retained.covector_kind,
        request=retained.request,
        terminal_state=retained.terminal_state,
        terminal_covector=retained.terminal_covector,
        initial_covector=retained.initial_covector,
        objective=retained.objective,
        checkpoint_manifest=retained.checkpoint_manifest,
        operation_trace=retained.operation_trace,
        storage=retained.storage,
        reverse_steps=retained.reverse_steps,
        accepted_envelope=retained.accepted_envelope,
        accepted_file_sha256=retained.accepted_file_sha256,
        capability=retained.capability,
    )
    payload_bytes = validated.accepted_envelope.payload.model_dump_json().encode("utf-8")
    envelope_bytes = validated.accepted_envelope.model_dump_json().encode("utf-8")
    payload_sha = sha256(payload_bytes).hexdigest()
    file_sha = sha256(envelope_bytes).hexdigest()
    if (
        payload_sha != validated.accepted_envelope.payload_sha256
        or file_sha != validated.accepted_file_sha256
    ):
        raise ValueError("optimizer adjoint result digests changed")
    context.require_capability(validated.capability, payload_sha, file_sha)

    operators = SpectralOperators(validated.request.trajectory_context.integration_config)
    base = _canonical_field(operators.project(validated.request.optimized_initial_field.as_array()))
    diagnostic_request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id=validated.request.optimized_initial_field_id,
        covector_field_id="terminal_enstrophy_gradient",
        base_field=freeze_optimizer_fourier_field(base),
        l2_covector=validated.initial_covector,
        target_enstrophy=validated.request.target_enstrophy,
        length_scale=request.metric.length_scale,
        structure_tolerance=request.structure_tolerance,
    )
    diagnostic = evaluate_fixed_enstrophy_geometry(operators, diagnostic_request)
    return G2OptimizerFixedEnstrophyGeometryResult(
        result_kind="optimizer_fixed_enstrophy_geometry",
        request=request,
        diagnostic_geometry=diagnostic,
    )


def retract_to_enstrophy(
    operators: SpectralOperators,
    request: G2RetractionRequest,
) -> G2RetractionResult:
    candidate = operators.project(request.base_field.as_array() + request.displacement.as_array())
    candidate_enstrophy = enstrophy(operators, candidate)
    if not np.isfinite(candidate_enstrophy) or candidate_enstrophy <= 0.0:
        raise ValueError("retraction requires positive finite candidate enstrophy")
    scale = sqrt(request.target_enstrophy / candidate_enstrophy)
    field = _canonical_field(operators.project(scale * candidate))
    _require_structure(operators, field, request.structure_tolerance)
    if (
        _relative_error(
            _direct_enstrophy(operators, field),
            request.target_enstrophy,
        )
        > request.structure_tolerance
    ):
        raise ValueError("retraction result failed its registered tolerance")
    return G2RetractionResult(
        result_kind="fixed_enstrophy_retraction",
        request=request,
        operator_config=operators.config,
        field=freeze_optimizer_fourier_field(field),
    )


def _signed_mode_indices(
    grid_size: GridSize,
    target_grid_size: GridSize,
) -> FourierModeIndexVector:
    indices = np.arange(grid_size, dtype=np.int64)
    signed_modes = np.where(indices < grid_size // 2, indices, indices - grid_size)
    return np.asarray(signed_modes % target_grid_size, dtype=np.int64)


def transfer_resolution(
    request: G2ResolutionTransferRequest,
) -> G2ResolutionTransferResult:
    source_operators = SpectralOperators(request.source_config)
    source_field = request.source_field.as_array()
    _require_structure(source_operators, source_field, request.structure_tolerance)
    if (
        _relative_error(
            _direct_enstrophy(source_operators, source_field),
            request.target_enstrophy,
        )
        > request.structure_tolerance
    ):
        raise ValueError("resolution-transfer source is not on the requested manifold")

    target_shape = (3,) + (request.target_config.grid_size,) * 3
    target = np.zeros(target_shape, dtype=COMPLEX_DTYPE, order="C")
    mapped_indices = _signed_mode_indices(
        request.source_config.grid_size,
        request.target_config.grid_size,
    )
    component_indices = np.arange(target.shape[0])
    target[np.ix_(component_indices, mapped_indices, mapped_indices, mapped_indices)] = source_field
    return G2ResolutionTransferResult(
        result_kind="resolution_transfer",
        request=request,
        target_field=freeze_optimizer_fourier_field(target),
    )
