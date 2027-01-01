from __future__ import annotations

# The numerical bootstrap must observe the process before NumPy is imported.
# ruff: noqa: I001

import logging
import os
from hashlib import sha256
from itertools import pairwise
from math import pi, sqrt
from typing import Literal, Self

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)
from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY as NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,
)
from ns_persistence._numerical_bootstrap import (
    NUMPY_IMPORTED_BEFORE_PACKAGE as NUMPY_IMPORTED_BEFORE_PACKAGE,
)

import numpy as np
from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.g2_optimizer import (
    enstrophy,
    evaluate_fixed_enstrophy_geometry,
    h1_apply,
    retract_to_enstrophy,
    terminal_enstrophy_covector,
    transfer_resolution,
)
from ns_persistence.g2_optimizer_models import (
    G2FixedEnstrophyGeometryRequest,
    G2ResolutionTransferRequest,
    G2RetractionRequest,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import FixedStepIntegrationConfig, ModeNetworkParameters
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    Enstrophy,
    FourierVelocityField,
    G2OptimizerFieldId,
    G2OptimizerFourierField,
    G2OptimizerProductionLengthScale,
    G2OptimizerRawScalar,
    G2OptimizerRelativeError,
    GatePassedFlag,
    HelicitySign,
    Sha256Digest,
    StepIndex,
    freeze_optimizer_fourier_field,
)

logger = logging.getLogger(__name__)

COMPLEX_DTYPE = np.dtype("<c16")
TARGET_ENSTROPHY: Enstrophy = 37.0
H1_LENGTH_SCALE: G2OptimizerProductionLengthScale = 1.0 / (2.0 * pi)
STRUCTURE_TOLERANCE: G2OptimizerRelativeError = 1.0e-12
RELATIVE_DENOMINATOR_FLOOR: G2OptimizerRelativeError = 1.0e-30
ARMIJO_COEFFICIENT: G2OptimizerRawScalar = 1.0e-4
MAXIMUM_ACCEPTED_ITERATIONS: StepIndex = 5
MAXIMUM_BACKTRACK_INDEX: StepIndex = 24
SPATIAL_RELATIVE_TOLERANCE: G2OptimizerRelativeError = 0.02
TEMPORAL_RELATIVE_TOLERANCE: G2OptimizerRelativeError = 0.01
TRANSFER_ENSTROPHY_TOLERANCE: G2OptimizerRelativeError = 1.0e-14
SOURCE_RECONNAISSANCE_RESULT_SHA256: Sha256Digest = (
    "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
)
INITIAL_SOURCE_FIELD_SHA256: Sha256Digest = (
    "4d0e71c193f2df09634e0deb9538aa6908a6ce6b8014407310b681b2e308cf03"
)
FIFTH_SOURCE_FIELD_SHA256: Sha256Digest = (
    "83016e8493f32016211e8e1c8a95dfc354faf81f075995fbcfc05c6d350e57fa"
)
INITIAL_TRANSFERRED_FIELD_SHA256: Sha256Digest = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d"
)
FIFTH_TRANSFERRED_FIELD_SHA256: Sha256Digest = (
    "760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99"
)
INITIAL_COARSE_OBJECTIVE: Enstrophy = 36.61406810279782
FIFTH_COARSE_OBJECTIVE: Enstrophy = 38.05088888010808

type G2FixedFieldRole = Literal[
    "initial_optimizer_field",
    "accepted_iteration_5_field",
]


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class _TransientFieldModel(_StrictFrozenModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class _ObjectiveGradient(_TransientFieldModel):
    objective: Enstrophy
    initial_covector: G2OptimizerFourierField


class G2ReconnaissanceScope(_StrictFrozenModel):
    mode: Literal["nonproduction"]
    evidence_class: Literal["calibration"]
    clay_door: Literal["none"]
    persistence: Literal["in_memory_only"]
    scientific_ceiling: Literal["numerical_reconnaissance_only"]


class G2ReconnaissanceTrial(_StrictFrozenModel):
    backtrack_index: StepIndex
    objective_before: Enstrophy
    slope: G2OptimizerRawScalar
    alpha_zero: G2OptimizerRawScalar
    alpha: G2OptimizerRawScalar
    armijo_coefficient: G2OptimizerRawScalar
    objective: Enstrophy
    armijo_lower_bound: G2OptimizerRawScalar
    enstrophy_relative_error: G2OptimizerRelativeError
    armijo_passed: GatePassedFlag
    strict_increase_passed: GatePassedFlag
    accepted: GatePassedFlag

    @model_validator(mode="after")
    def acceptance_is_reconstructed(self) -> Self:
        if self.backtrack_index > MAXIMUM_BACKTRACK_INDEX:
            raise ValueError("reconnaissance trial exceeds the backtrack limit")
        expected_alpha = self.alpha_zero * 2.0 ** (-self.backtrack_index)
        expected_lower_bound = (
            self.objective_before + self.armijo_coefficient * self.alpha * self.slope
        )
        expected_armijo = self.objective >= expected_lower_bound
        expected_strict_increase = self.objective > self.objective_before
        expected_acceptance = (
            self.enstrophy_relative_error <= 1.0e-12
            and expected_armijo
            and expected_strict_increase
        )
        if (
            not 0.0 < self.alpha_zero <= 1.0
            or self.slope <= 0.0
            or self.armijo_coefficient != ARMIJO_COEFFICIENT
            or self.alpha != expected_alpha
            or self.armijo_lower_bound != expected_lower_bound
            or self.armijo_passed is not expected_armijo
            or self.strict_increase_passed is not expected_strict_increase
            or self.accepted is not expected_acceptance
        ):
            raise ValueError("reconnaissance trial acceptance does not reconstruct")
        return self


class G2ReconnaissanceIteration(_StrictFrozenModel):
    iteration_index: StepIndex
    objective_before: Enstrophy
    objective_after: Enstrophy
    accepted_alpha: G2OptimizerRawScalar
    slope: G2OptimizerRawScalar
    slope_riesz_relative_error: G2OptimizerRelativeError
    rho: G2OptimizerRawScalar
    accepted_enstrophy_relative_error: G2OptimizerRelativeError
    trials: tuple[G2ReconnaissanceTrial, ...]

    @model_validator(mode="after")
    def accepted_trial_is_exact(self) -> Self:
        if len(self.trials) > MAXIMUM_BACKTRACK_INDEX + 1:
            raise ValueError("reconnaissance iteration exceeds the trial limit")
        if (
            not self.trials
            or tuple(trial.backtrack_index for trial in self.trials)
            != tuple(range(len(self.trials)))
            or any(trial.accepted for trial in self.trials[:-1])
            or not self.trials[-1].accepted
            or any(
                trial.objective_before != self.objective_before
                or trial.slope != self.slope
                or trial.alpha_zero != self.trials[0].alpha_zero
                for trial in self.trials
            )
            or self.accepted_alpha != self.trials[-1].alpha
            or self.objective_after != self.trials[-1].objective
            or self.accepted_enstrophy_relative_error != self.trials[-1].enstrophy_relative_error
            or self.objective_after <= self.objective_before
            or self.slope <= 0.0
            or self.rho < 0.0
            or self.slope_riesz_relative_error > 1.0e-12
        ):
            raise ValueError("reconnaissance accepted iteration is inconsistent")
        return self


class G2ReconnaissanceResult(_StrictFrozenModel):
    run_id: Literal["g2-nonproduction-reconnaissance-v1"]
    scope: G2ReconnaissanceScope
    config: FixedStepIntegrationConfig
    target_enstrophy: Enstrophy
    h1_length_scale: G2OptimizerProductionLengthScale
    maximum_accepted_iterations: StepIndex
    status: Literal["iteration_cap_reached"]
    accepted_iterations: StepIndex
    initial_enstrophy_relative_error: G2OptimizerRelativeError
    objective_sequence: tuple[Enstrophy, ...]
    accepted_alphas: tuple[G2OptimizerRawScalar, ...]
    accepted_enstrophy_relative_errors: tuple[G2OptimizerRelativeError, ...]
    iterations: tuple[G2ReconnaissanceIteration, ...]

    @model_validator(mode="after")
    def run_is_self_consistent(self) -> Self:
        if not self.iterations:
            raise ValueError("reconnaissance result has no accepted iterations")
        iteration_indices = tuple(iteration.iteration_index for iteration in self.iterations)
        expected_objectives = (
            self.iterations[0].objective_before,
            *(iteration.objective_after for iteration in self.iterations),
        )
        objective_chain = all(
            current.objective_before == previous.objective_after
            for previous, current in zip(self.iterations, self.iterations[1:], strict=False)
        )
        strict_objectives = all(after > before for before, after in pairwise(expected_objectives))
        if (
            self.config != frozen_g2_reconnaissance_config()
            or self.target_enstrophy != TARGET_ENSTROPHY
            or self.h1_length_scale != H1_LENGTH_SCALE
            or self.maximum_accepted_iterations != MAXIMUM_ACCEPTED_ITERATIONS
            or self.accepted_iterations != len(self.iterations)
            or self.accepted_iterations > self.maximum_accepted_iterations
            or iteration_indices != tuple(range(self.accepted_iterations))
            or not objective_chain
            or not strict_objectives
            or self.initial_enstrophy_relative_error > STRUCTURE_TOLERANCE
            or len(self.objective_sequence) != self.accepted_iterations + 1
            or self.objective_sequence != expected_objectives
            or self.accepted_alphas
            != tuple(iteration.accepted_alpha for iteration in self.iterations)
            or self.accepted_enstrophy_relative_errors
            != tuple(iteration.accepted_enstrophy_relative_error for iteration in self.iterations)
            or self.accepted_iterations != self.maximum_accepted_iterations
        ):
            raise ValueError("reconnaissance result is inconsistent")
        return self


class _G2ReconnaissanceExecution(_TransientFieldModel):
    result: G2ReconnaissanceResult
    initial_field: G2OptimizerFourierField
    accepted_iteration_5_field: G2OptimizerFourierField


class _G2FixedFieldTransfer(_TransientFieldModel):
    role: G2FixedFieldRole
    source_field_id: G2OptimizerFieldId
    transferred_field_id: G2OptimizerFieldId
    source_field: G2OptimizerFourierField
    transferred_field: G2OptimizerFourierField
    common_source_sha256: Sha256Digest
    common_target_sha256: Sha256Digest
    source_nyquist_positive_zero: GatePassedFlag
    new_modes_positive_zero: GatePassedFlag
    target_structure_passed: GatePassedFlag
    target_relative_error: G2OptimizerRelativeError
    enstrophy_relative_error: G2OptimizerRelativeError


class G2FixedFieldReevaluation(_StrictFrozenModel):
    role: G2FixedFieldRole
    source_field_id: G2OptimizerFieldId
    transferred_field_id: G2OptimizerFieldId
    source_field_sha256: Sha256Digest
    transferred_field_sha256: Sha256Digest
    common_source_sha256: Sha256Digest
    common_target_sha256: Sha256Digest
    source_nyquist_positive_zero: GatePassedFlag
    new_modes_positive_zero: GatePassedFlag
    target_structure_passed: GatePassedFlag
    transfer_target_relative_error: G2OptimizerRelativeError
    transfer_enstrophy_relative_error: G2OptimizerRelativeError
    transfer_passed: GatePassedFlag
    coarse_objective: Enstrophy
    spatial_objective: Enstrophy
    temporal_objective: Enstrophy
    spatial_relative_difference: G2OptimizerRelativeError
    temporal_relative_difference: G2OptimizerRelativeError
    combined_refinement_uncertainty: G2OptimizerRawScalar
    spatial_passed: GatePassedFlag
    temporal_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def fixed_field_evidence_is_reconstructed(self) -> Self:
        if self.role == "initial_optimizer_field":
            expected_source_id = "initial_optimizer_field_n24"
            expected_transferred_id = "initial_optimizer_field_n48"
            expected_source_sha256 = INITIAL_SOURCE_FIELD_SHA256
            expected_transferred_sha256 = INITIAL_TRANSFERRED_FIELD_SHA256
            expected_coarse_objective = INITIAL_COARSE_OBJECTIVE
        else:
            expected_source_id = "accepted_iteration_5_field_n24"
            expected_transferred_id = "accepted_iteration_5_field_n48"
            expected_source_sha256 = FIFTH_SOURCE_FIELD_SHA256
            expected_transferred_sha256 = FIFTH_TRANSFERRED_FIELD_SHA256
            expected_coarse_objective = FIFTH_COARSE_OBJECTIVE
        expected_spatial_difference = abs(self.spatial_objective - self.coarse_objective) / max(
            self.spatial_objective,
            self.coarse_objective,
            1.0,
        )
        expected_temporal_difference = abs(self.temporal_objective - self.spatial_objective) / max(
            self.temporal_objective,
            self.spatial_objective,
            1.0,
        )
        expected_uncertainty = abs(self.spatial_objective - self.coarse_objective) + abs(
            self.temporal_objective - self.spatial_objective
        )
        expected_transfer_passed = (
            self.common_source_sha256 == self.source_field_sha256
            and self.common_target_sha256 == self.common_source_sha256
            and self.source_nyquist_positive_zero
            and self.new_modes_positive_zero
            and self.target_structure_passed
            and self.transfer_target_relative_error <= STRUCTURE_TOLERANCE
            and self.transfer_enstrophy_relative_error <= TRANSFER_ENSTROPHY_TOLERANCE
        )
        expected_spatial_passed = expected_spatial_difference <= SPATIAL_RELATIVE_TOLERANCE
        expected_temporal_passed = expected_temporal_difference <= TEMPORAL_RELATIVE_TOLERANCE
        expected_passed = (
            expected_transfer_passed and expected_spatial_passed and expected_temporal_passed
        )
        if (
            self.source_field_id != expected_source_id
            or self.transferred_field_id != expected_transferred_id
            or self.source_field_sha256 != expected_source_sha256
            or self.transferred_field_sha256 != expected_transferred_sha256
            or self.coarse_objective != expected_coarse_objective
            or self.spatial_relative_difference != expected_spatial_difference
            or self.temporal_relative_difference != expected_temporal_difference
            or self.combined_refinement_uncertainty != expected_uncertainty
            or self.transfer_passed is not expected_transfer_passed
            or self.spatial_passed is not expected_spatial_passed
            or self.temporal_passed is not expected_temporal_passed
            or self.passed is not expected_passed
        ):
            raise ValueError("fixed-field reevaluation evidence does not reconstruct")
        return self


class G2FixedFieldReevaluationResult(_StrictFrozenModel):
    run_id: Literal["g2-fixed-field-reevaluation-v1"]
    scope: G2ReconnaissanceScope
    source_reconnaissance_result_sha256: Sha256Digest
    coarse_config: FixedStepIntegrationConfig
    spatial_config: FixedStepIntegrationConfig
    temporal_config: FixedStepIntegrationConfig
    fields: tuple[G2FixedFieldReevaluation, G2FixedFieldReevaluation]
    coarse_gain: G2OptimizerRawScalar
    spatial_gain: G2OptimizerRawScalar
    temporal_gain: G2OptimizerRawScalar
    combined_refinement_uncertainty: G2OptimizerRawScalar
    refined_gain_positive: GatePassedFlag
    refinement_separated: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def fixed_field_result_is_reconstructed(self) -> Self:
        initial, fifth = self.fields
        expected_coarse_gain = fifth.coarse_objective - initial.coarse_objective
        expected_spatial_gain = fifth.spatial_objective - initial.spatial_objective
        expected_temporal_gain = fifth.temporal_objective - initial.temporal_objective
        expected_uncertainty = (
            initial.combined_refinement_uncertainty + fifth.combined_refinement_uncertainty
        )
        expected_positive = expected_temporal_gain > 0.0
        expected_separated = expected_temporal_gain > expected_uncertainty
        expected_passed = (
            initial.passed and fifth.passed and expected_positive and expected_separated
        )
        if (
            self.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
            or self.coarse_config != frozen_g2_reconnaissance_config()
            or self.spatial_config != frozen_g2_spatial_reevaluation_config()
            or self.temporal_config != frozen_g2_temporal_reevaluation_config()
            or (initial.role, fifth.role)
            != ("initial_optimizer_field", "accepted_iteration_5_field")
            or self.coarse_gain != expected_coarse_gain
            or self.spatial_gain != expected_spatial_gain
            or self.temporal_gain != expected_temporal_gain
            or self.combined_refinement_uncertainty != expected_uncertainty
            or self.refined_gain_positive is not expected_positive
            or self.refinement_separated is not expected_separated
            or self.passed is not expected_passed
        ):
            raise ValueError("fixed-field reevaluation result does not reconstruct")
        return self


class _G2FixedFieldReevaluationExecution(_TransientFieldModel):
    result: G2FixedFieldReevaluationResult
    source_reconnaissance_execution: _G2ReconnaissanceExecution
    transfers: tuple[_G2FixedFieldTransfer, _G2FixedFieldTransfer]


def frozen_g2_reconnaissance_config() -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=24,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
        final_time=0.015,
        time_step=0.0005,
        step_count=30,
    )


def frozen_g2_spatial_reevaluation_config() -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=48,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
        final_time=0.015,
        time_step=0.0005,
        step_count=30,
    )


def frozen_g2_temporal_reevaluation_config() -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=48,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
        final_time=0.015,
        time_step=0.00025,
        step_count=60,
    )


def _canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=COMPLEX_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _relative_error(
    left: G2OptimizerRawScalar,
    right: G2OptimizerRawScalar,
) -> G2OptimizerRelativeError:
    return abs(left - right) / max(abs(left), abs(right), RELATIVE_DENOMINATOR_FLOOR)


def _initial_field(
    config: FixedStepIntegrationConfig,
    operators: SpectralOperators,
) -> FourierVelocityField:
    parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.45,
        new_mode_energy_share=0.30,
        relative_phase_radians=1.75,
        vertical_helicity=HelicitySign.POSITIVE,
        oblique_helicity=HelicitySign.POSITIVE,
    )
    raw = normalized_mode_network_hat(minimal_connected_rank_three_family(config, parameters))
    projected = _canonical_field(operators.project(raw))
    raw_enstrophy = enstrophy(operators, projected)
    if not np.isfinite(raw_enstrophy) or raw_enstrophy <= 0.0:
        raise ValueError("reconnaissance fixture has nonpositive enstrophy")
    return _canonical_field(operators.project(sqrt(TARGET_ENSTROPHY / raw_enstrophy) * projected))


def _objective_only(
    config: FixedStepIntegrationConfig,
    initial: FourierVelocityField,
) -> Enstrophy:
    integrator = FixedStepIntegratingFactorRK4(config)
    state = _canonical_field(integrator.operators.project(initial))
    for _step_index in range(config.step_count):
        state = _canonical_field(integrator.step(state))
    return enstrophy(integrator.operators, state)


def _objective_gradient_full_history(
    config: FixedStepIntegrationConfig,
    initial: FourierVelocityField,
) -> _ObjectiveGradient:
    integrator = FixedStepIntegratingFactorRK4(config)
    operators = integrator.operators
    states = [_canonical_field(operators.project(initial))]
    for _step_index in range(config.step_count):
        states.append(_canonical_field(integrator.step(states[-1])))
    terminal = states[-1]
    incoming = terminal_enstrophy_covector(operators, terminal)
    for step_index in range(config.step_count - 1, -1, -1):
        (recomputed_terminal, initial_covector), _stages = integrator.step_with_adjoint(
            states[step_index],
            incoming,
        )
        if not np.array_equal(recomputed_terminal, states[step_index + 1]):
            raise RuntimeError("full-history reverse replay changed an accepted state")
        incoming = _canonical_field(initial_covector)
    return _ObjectiveGradient(
        objective=enstrophy(operators, terminal),
        initial_covector=freeze_optimizer_fourier_field(incoming),
    )


def _h1_norm(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> G2OptimizerRawScalar:
    applied = h1_apply(operators, field, H1_LENGTH_SCALE)
    return sqrt(max(operators.energy_inner_product(applied, field), 0.0))


def require_frozen_g2_reconnaissance_environment() -> GatePassedFlag:
    expected_values = tuple("1" for _ in NUMERICAL_THREAD_ENVIRONMENT)
    live_values = tuple(os.environ.get(name) for name in NUMERICAL_THREAD_ENVIRONMENT)
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != expected_values
        or live_values != expected_values
    ):
        raise RuntimeError("G2 reconnaissance numerical environment is not frozen")
    return True


def _run_g2_optimizer_reconnaissance_execution() -> _G2ReconnaissanceExecution:
    require_frozen_g2_reconnaissance_environment()
    config = frozen_g2_reconnaissance_config()
    operators = SpectralOperators(config)
    current = _initial_field(config, operators)
    initial_field = freeze_optimizer_fourier_field(current)
    initial_error = _relative_error(enstrophy(operators, current), TARGET_ENSTROPHY)
    iterations: list[G2ReconnaissanceIteration] = []

    for iteration_index in range(MAXIMUM_ACCEPTED_ITERATIONS):
        gradient = _objective_gradient_full_history(config, current)
        geometry = evaluate_fixed_enstrophy_geometry(
            operators,
            G2FixedEnstrophyGeometryRequest(
                request_kind="fixed_enstrophy_geometry",
                base_field_id="reconnaissance_current",
                covector_field_id="reconnaissance_initial_covector",
                base_field=freeze_optimizer_fourier_field(current),
                l2_covector=gradient.initial_covector,
                target_enstrophy=TARGET_ENSTROPHY,
                length_scale=H1_LENGTH_SCALE,
                structure_tolerance=STRUCTURE_TOLERANCE,
            ),
        )
        riesz = geometry.riesz_covector.as_array()
        projected_gradient = geometry.projected_tangent.as_array()
        direction = geometry.retraction_tangent.as_array()
        slope = operators.energy_inner_product(gradient.initial_covector.as_array(), direction)
        h1_pairing = operators.energy_inner_product(
            h1_apply(operators, projected_gradient, H1_LENGTH_SCALE),
            direction,
        )
        slope_riesz_error = _relative_error(slope, h1_pairing)
        if slope <= 0.0 or slope_riesz_error > STRUCTURE_TOLERANCE:
            raise RuntimeError("reconnaissance projected direction failed its ascent identity")
        rho = _h1_norm(operators, direction) / max(
            _h1_norm(operators, riesz),
            RELATIVE_DENOMINATOR_FLOOR,
        )
        direction_enstrophy_norm = sqrt(max(2.0 * enstrophy(operators, direction), 0.0))
        alpha_zero = min(
            1.0,
            0.25
            * sqrt(2.0 * TARGET_ENSTROPHY)
            / max(direction_enstrophy_norm, RELATIVE_DENOMINATOR_FLOOR),
        )
        trials: list[G2ReconnaissanceTrial] = []
        accepted_field: FourierVelocityField | None = None
        for backtrack_index in range(MAXIMUM_BACKTRACK_INDEX + 1):
            alpha = alpha_zero * 2.0 ** (-backtrack_index)
            retraction = retract_to_enstrophy(
                operators,
                G2RetractionRequest(
                    request_kind="fixed_enstrophy_retraction",
                    base_field_id="reconnaissance_current",
                    displacement_field_id="reconnaissance_armijo_displacement",
                    base_field=freeze_optimizer_fourier_field(current),
                    displacement=freeze_optimizer_fourier_field(alpha * direction),
                    target_enstrophy=TARGET_ENSTROPHY,
                    structure_tolerance=STRUCTURE_TOLERANCE,
                ),
            )
            candidate = retraction.field.as_array()
            objective = _objective_only(config, candidate)
            armijo_lower_bound = gradient.objective + ARMIJO_COEFFICIENT * alpha * slope
            armijo_passed = objective >= armijo_lower_bound
            strict_increase_passed = objective > gradient.objective
            accepted = armijo_passed and strict_increase_passed
            trials.append(
                G2ReconnaissanceTrial(
                    backtrack_index=backtrack_index,
                    objective_before=gradient.objective,
                    slope=slope,
                    alpha_zero=alpha_zero,
                    alpha=alpha,
                    armijo_coefficient=ARMIJO_COEFFICIENT,
                    objective=objective,
                    armijo_lower_bound=armijo_lower_bound,
                    enstrophy_relative_error=retraction.relative_error,
                    armijo_passed=armijo_passed,
                    strict_increase_passed=strict_increase_passed,
                    accepted=accepted,
                )
            )
            if accepted:
                accepted_field = _canonical_field(candidate)
                break
        if accepted_field is None:
            raise RuntimeError("reconnaissance exhausted the frozen Armijo trials")
        accepted_trial = trials[-1]
        iterations.append(
            G2ReconnaissanceIteration(
                iteration_index=iteration_index,
                objective_before=gradient.objective,
                objective_after=accepted_trial.objective,
                accepted_alpha=accepted_trial.alpha,
                slope=slope,
                slope_riesz_relative_error=slope_riesz_error,
                rho=rho,
                accepted_enstrophy_relative_error=accepted_trial.enstrophy_relative_error,
                trials=tuple(trials),
            )
        )
        current = accepted_field

    result = G2ReconnaissanceResult(
        run_id="g2-nonproduction-reconnaissance-v1",
        scope=G2ReconnaissanceScope(
            mode="nonproduction",
            evidence_class="calibration",
            clay_door="none",
            persistence="in_memory_only",
            scientific_ceiling="numerical_reconnaissance_only",
        ),
        config=config,
        target_enstrophy=TARGET_ENSTROPHY,
        h1_length_scale=H1_LENGTH_SCALE,
        maximum_accepted_iterations=MAXIMUM_ACCEPTED_ITERATIONS,
        status="iteration_cap_reached",
        accepted_iterations=len(iterations),
        initial_enstrophy_relative_error=initial_error,
        objective_sequence=(
            iterations[0].objective_before,
            *(iteration.objective_after for iteration in iterations),
        ),
        accepted_alphas=tuple(iteration.accepted_alpha for iteration in iterations),
        accepted_enstrophy_relative_errors=tuple(
            iteration.accepted_enstrophy_relative_error for iteration in iterations
        ),
        iterations=tuple(iterations),
    )
    return _G2ReconnaissanceExecution(
        result=result,
        initial_field=initial_field,
        accepted_iteration_5_field=freeze_optimizer_fourier_field(current),
    )


def run_g2_optimizer_reconnaissance() -> G2ReconnaissanceResult:
    return _run_g2_optimizer_reconnaissance_execution().result


def _field_sha256(field: G2OptimizerFourierField) -> Sha256Digest:
    return sha256(field.to_bytes()).hexdigest()


def _require_fixed_field_source_preflight(
    execution: _G2ReconnaissanceExecution,
) -> Sha256Digest:
    source_result_sha256 = sha256(execution.result.model_dump_json().encode("utf-8")).hexdigest()
    if source_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256:
        raise RuntimeError("fixed-field source reconnaissance result changed")
    source_hashes = (
        _field_sha256(execution.initial_field),
        _field_sha256(execution.accepted_iteration_5_field),
    )
    if source_hashes != (INITIAL_SOURCE_FIELD_SHA256, FIFTH_SOURCE_FIELD_SHA256):
        raise RuntimeError("fixed-field N24 source identity changed")
    return source_result_sha256


def _transfer_fixed_field(
    role: G2FixedFieldRole,
    source_field_id: G2OptimizerFieldId,
    transferred_field_id: G2OptimizerFieldId,
    source_field: G2OptimizerFourierField,
) -> _G2FixedFieldTransfer:
    coarse_config = frozen_g2_reconnaissance_config()
    spatial_config = frozen_g2_spatial_reevaluation_config()
    transfer = transfer_resolution(
        G2ResolutionTransferRequest(
            request_kind="resolution_transfer",
            source_field_id=source_field_id,
            target_field_id=transferred_field_id,
            source_config=coarse_config,
            target_config=spatial_config,
            source_field=source_field,
            target_enstrophy=TARGET_ENSTROPHY,
            structure_tolerance=STRUCTURE_TOLERANCE,
            enstrophy_relative_tolerance=TRANSFER_ENSTROPHY_TOLERANCE,
        )
    )
    return _G2FixedFieldTransfer(
        role=role,
        source_field_id=source_field_id,
        transferred_field_id=transferred_field_id,
        source_field=source_field,
        transferred_field=transfer.target_field,
        common_source_sha256=transfer.common_source_sha256,
        common_target_sha256=transfer.common_target_sha256,
        source_nyquist_positive_zero=transfer.source_nyquist_positive_zero,
        new_modes_positive_zero=transfer.new_modes_positive_zero,
        target_structure_passed=transfer.target_structure_passed,
        target_relative_error=transfer.target_relative_error,
        enstrophy_relative_error=transfer.enstrophy_relative_error,
    )


def _transfer_fixed_fields(
    execution: _G2ReconnaissanceExecution,
) -> tuple[_G2FixedFieldTransfer, _G2FixedFieldTransfer]:
    return (
        _transfer_fixed_field(
            "initial_optimizer_field",
            "initial_optimizer_field_n24",
            "initial_optimizer_field_n48",
            execution.initial_field,
        ),
        _transfer_fixed_field(
            "accepted_iteration_5_field",
            "accepted_iteration_5_field_n24",
            "accepted_iteration_5_field_n48",
            execution.accepted_iteration_5_field,
        ),
    )


def _require_fixed_field_transfer_preflight(
    transfers: tuple[_G2FixedFieldTransfer, _G2FixedFieldTransfer],
) -> None:
    initial, fifth = transfers
    if (
        (initial.role, fifth.role) != ("initial_optimizer_field", "accepted_iteration_5_field")
        or (initial.source_field_id, fifth.source_field_id)
        != ("initial_optimizer_field_n24", "accepted_iteration_5_field_n24")
        or (initial.transferred_field_id, fifth.transferred_field_id)
        != ("initial_optimizer_field_n48", "accepted_iteration_5_field_n48")
    ):
        raise RuntimeError("fixed-field transfer identities changed")
    target_hashes = (
        _field_sha256(initial.transferred_field),
        _field_sha256(fifth.transferred_field),
    )
    if target_hashes != (
        INITIAL_TRANSFERRED_FIELD_SHA256,
        FIFTH_TRANSFERRED_FIELD_SHA256,
    ):
        raise RuntimeError("fixed-field N48 transferred identity changed")
    expected_source_hashes = (INITIAL_SOURCE_FIELD_SHA256, FIFTH_SOURCE_FIELD_SHA256)
    for transfer, expected_source_sha256 in zip(
        transfers,
        expected_source_hashes,
        strict=True,
    ):
        if (
            _field_sha256(transfer.source_field) != expected_source_sha256
            or transfer.common_source_sha256 != expected_source_sha256
            or transfer.common_target_sha256 != transfer.common_source_sha256
            or not transfer.source_nyquist_positive_zero
            or not transfer.new_modes_positive_zero
            or not transfer.target_structure_passed
            or transfer.target_relative_error > STRUCTURE_TOLERANCE
            or transfer.enstrophy_relative_error > TRANSFER_ENSTROPHY_TOLERANCE
        ):
            raise RuntimeError("fixed-field resolution transfer gate failed")


def _evaluate_fixed_field(transfer: _G2FixedFieldTransfer) -> G2FixedFieldReevaluation:
    coarse_config = frozen_g2_reconnaissance_config()
    spatial_config = frozen_g2_spatial_reevaluation_config()
    temporal_config = frozen_g2_temporal_reevaluation_config()
    coarse_objective = _objective_only(coarse_config, transfer.source_field.as_array())
    transferred_field = transfer.transferred_field.as_array()
    spatial_objective = _objective_only(spatial_config, transferred_field)
    temporal_objective = _objective_only(temporal_config, transferred_field)
    spatial_relative_difference = abs(spatial_objective - coarse_objective) / max(
        spatial_objective,
        coarse_objective,
        1.0,
    )
    temporal_relative_difference = abs(temporal_objective - spatial_objective) / max(
        temporal_objective,
        spatial_objective,
        1.0,
    )
    combined_refinement_uncertainty = abs(spatial_objective - coarse_objective) + abs(
        temporal_objective - spatial_objective
    )
    transfer_passed = (
        transfer.common_source_sha256 == _field_sha256(transfer.source_field)
        and transfer.common_target_sha256 == transfer.common_source_sha256
        and transfer.source_nyquist_positive_zero
        and transfer.new_modes_positive_zero
        and transfer.target_structure_passed
        and transfer.target_relative_error <= STRUCTURE_TOLERANCE
        and transfer.enstrophy_relative_error <= TRANSFER_ENSTROPHY_TOLERANCE
    )
    spatial_passed = spatial_relative_difference <= SPATIAL_RELATIVE_TOLERANCE
    temporal_passed = temporal_relative_difference <= TEMPORAL_RELATIVE_TOLERANCE
    return G2FixedFieldReevaluation(
        role=transfer.role,
        source_field_id=transfer.source_field_id,
        transferred_field_id=transfer.transferred_field_id,
        source_field_sha256=_field_sha256(transfer.source_field),
        transferred_field_sha256=_field_sha256(transfer.transferred_field),
        common_source_sha256=transfer.common_source_sha256,
        common_target_sha256=transfer.common_target_sha256,
        source_nyquist_positive_zero=transfer.source_nyquist_positive_zero,
        new_modes_positive_zero=transfer.new_modes_positive_zero,
        target_structure_passed=transfer.target_structure_passed,
        transfer_target_relative_error=transfer.target_relative_error,
        transfer_enstrophy_relative_error=transfer.enstrophy_relative_error,
        transfer_passed=transfer_passed,
        coarse_objective=coarse_objective,
        spatial_objective=spatial_objective,
        temporal_objective=temporal_objective,
        spatial_relative_difference=spatial_relative_difference,
        temporal_relative_difference=temporal_relative_difference,
        combined_refinement_uncertainty=combined_refinement_uncertainty,
        spatial_passed=spatial_passed,
        temporal_passed=temporal_passed,
        passed=transfer_passed and spatial_passed and temporal_passed,
    )


def _run_g2_fixed_field_reevaluation_execution() -> _G2FixedFieldReevaluationExecution:
    execution = _run_g2_optimizer_reconnaissance_execution()
    source_result_sha256 = _require_fixed_field_source_preflight(execution)
    transfers = _transfer_fixed_fields(execution)
    _require_fixed_field_transfer_preflight(transfers)
    initial = _evaluate_fixed_field(transfers[0])
    fifth = _evaluate_fixed_field(transfers[1])
    coarse_gain = fifth.coarse_objective - initial.coarse_objective
    spatial_gain = fifth.spatial_objective - initial.spatial_objective
    temporal_gain = fifth.temporal_objective - initial.temporal_objective
    combined_uncertainty = (
        initial.combined_refinement_uncertainty + fifth.combined_refinement_uncertainty
    )
    refined_gain_positive = temporal_gain > 0.0
    refinement_separated = temporal_gain > combined_uncertainty
    result = G2FixedFieldReevaluationResult(
        run_id="g2-fixed-field-reevaluation-v1",
        scope=G2ReconnaissanceScope(
            mode="nonproduction",
            evidence_class="calibration",
            clay_door="none",
            persistence="in_memory_only",
            scientific_ceiling="numerical_reconnaissance_only",
        ),
        source_reconnaissance_result_sha256=source_result_sha256,
        coarse_config=frozen_g2_reconnaissance_config(),
        spatial_config=frozen_g2_spatial_reevaluation_config(),
        temporal_config=frozen_g2_temporal_reevaluation_config(),
        fields=(initial, fifth),
        coarse_gain=coarse_gain,
        spatial_gain=spatial_gain,
        temporal_gain=temporal_gain,
        combined_refinement_uncertainty=combined_uncertainty,
        refined_gain_positive=refined_gain_positive,
        refinement_separated=refinement_separated,
        passed=initial.passed and fifth.passed and refined_gain_positive and refinement_separated,
    )
    return _G2FixedFieldReevaluationExecution(
        result=result,
        source_reconnaissance_execution=execution,
        transfers=transfers,
    )


def run_g2_fixed_field_reevaluation() -> G2FixedFieldReevaluationResult:
    return _run_g2_fixed_field_reevaluation_execution().result


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logger.info("%s", run_g2_optimizer_reconnaissance().model_dump_json())


if __name__ == "__main__":
    main()
