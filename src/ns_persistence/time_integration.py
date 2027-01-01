from __future__ import annotations

import numpy as np

from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    FourierFieldOperator,
    FourierVelocityField,
    IntegratingFactorPair,
    IntegrationStepFields,
    StateAdjointIntegrationStepFields,
    StateTangentIntegrationStepFields,
    TimeStep,
)

RK4_HALF = 0.5
RK4_ONE_SIXTH = 1.0 / 6.0
RK4_DOUBLE = 2.0


def _integrating_factor_rk4_step(
    velocity_hat: FourierVelocityField,
    time_step: TimeStep,
    integrating_factors: IntegratingFactorPair,
    nonlinear_operator: FourierFieldOperator,
    projector: FourierFieldOperator,
) -> IntegrationStepFields:
    half_factor, full_factor = integrating_factors
    initial = projector(velocity_hat)
    nonlinear_1 = nonlinear_operator(initial)
    stage_2 = projector(half_factor * (initial + RK4_HALF * time_step * nonlinear_1))
    nonlinear_2 = nonlinear_operator(stage_2)
    stage_3 = projector(half_factor * initial + RK4_HALF * time_step * nonlinear_2)
    nonlinear_3 = nonlinear_operator(stage_3)
    stage_4 = projector(full_factor * initial + time_step * half_factor * nonlinear_3)
    nonlinear_4 = nonlinear_operator(stage_4)
    updated = full_factor * initial + time_step * RK4_ONE_SIXTH * (
        full_factor * nonlinear_1
        + RK4_DOUBLE * half_factor * nonlinear_2
        + RK4_DOUBLE * half_factor * nonlinear_3
        + nonlinear_4
    )
    terminal = projector(np.asarray(updated, dtype=np.complex128))
    return terminal, (initial, stage_2, stage_3, stage_4)


class FixedStepIntegratingFactorRK4:
    def __init__(self, config: FixedStepIntegrationConfig) -> None:
        self.config = config
        self.operators = SpectralOperators(config)
        self.time_step = config.time_step
        heat_exponent = config.viscosity * self.operators.wave_number_squared * self.time_step
        self.half_heat_factor = np.exp(-RK4_HALF * heat_exponent)
        self.full_heat_factor = np.exp(-heat_exponent)

    def step(self, velocity_hat: FourierVelocityField) -> FourierVelocityField:
        terminal, _ = self.step_with_stages(velocity_hat)
        return terminal

    def step_with_stages(self, velocity_hat: FourierVelocityField) -> IntegrationStepFields:
        return _integrating_factor_rk4_step(
            velocity_hat,
            self.time_step,
            (self.half_heat_factor, self.full_heat_factor),
            self.operators.nonlinear_hat,
            self.operators.project,
        )

    def step_with_tangent(
        self,
        velocity_hat: FourierVelocityField,
        direction_hat: FourierVelocityField,
    ) -> StateTangentIntegrationStepFields:
        terminal, stages = _integrating_factor_rk4_step(
            velocity_hat,
            self.time_step,
            (self.half_heat_factor, self.full_heat_factor),
            self.operators.nonlinear_hat,
            self.operators.project,
        )
        initial, stage_2, stage_3, stage_4 = stages
        tangent_initial = self.operators.project(direction_hat)
        tangent_nonlinear_1 = self.operators.linearized_nonlinear_hat(
            initial,
            tangent_initial,
        )
        tangent_stage_2 = self.operators.project(
            self.half_heat_factor
            * (tangent_initial + RK4_HALF * self.time_step * tangent_nonlinear_1)
        )
        tangent_nonlinear_2 = self.operators.linearized_nonlinear_hat(
            stage_2,
            tangent_stage_2,
        )
        tangent_stage_3 = self.operators.project(
            self.half_heat_factor * tangent_initial
            + RK4_HALF * self.time_step * tangent_nonlinear_2
        )
        tangent_nonlinear_3 = self.operators.linearized_nonlinear_hat(
            stage_3,
            tangent_stage_3,
        )
        tangent_stage_4 = self.operators.project(
            self.full_heat_factor * tangent_initial
            + self.time_step * self.half_heat_factor * tangent_nonlinear_3
        )
        tangent_nonlinear_4 = self.operators.linearized_nonlinear_hat(
            stage_4,
            tangent_stage_4,
        )
        tangent_updated = self.full_heat_factor * tangent_initial + (
            self.time_step
            * RK4_ONE_SIXTH
            * (
                self.full_heat_factor * tangent_nonlinear_1
                + RK4_DOUBLE * self.half_heat_factor * tangent_nonlinear_2
                + RK4_DOUBLE * self.half_heat_factor * tangent_nonlinear_3
                + tangent_nonlinear_4
            )
        )
        tangent_terminal = self.operators.project(np.asarray(tangent_updated, dtype=np.complex128))
        stage_pairs = (
            (initial, tangent_initial),
            (stage_2, tangent_stage_2),
            (stage_3, tangent_stage_3),
            (stage_4, tangent_stage_4),
        )
        return (terminal, tangent_terminal), stage_pairs

    def step_with_adjoint(
        self,
        state_hat: FourierVelocityField,
        terminal_covector_hat: FourierVelocityField,
    ) -> StateAdjointIntegrationStepFields:
        terminal, stages = _integrating_factor_rk4_step(
            state_hat,
            self.time_step,
            (self.half_heat_factor, self.full_heat_factor),
            self.operators.nonlinear_hat,
            self.operators.project,
        )
        initial, stage_2, stage_3, stage_4 = stages
        projected_terminal_covector = self.operators.project(terminal_covector_hat)

        initial_covector = self.full_heat_factor * projected_terminal_covector
        nonlinear_1_covector = (
            self.time_step * RK4_ONE_SIXTH * self.full_heat_factor * projected_terminal_covector
        )
        nonlinear_2_covector = (
            self.time_step
            * RK4_ONE_SIXTH
            * RK4_DOUBLE
            * self.half_heat_factor
            * projected_terminal_covector
        )
        nonlinear_3_covector = (
            self.time_step
            * RK4_ONE_SIXTH
            * RK4_DOUBLE
            * self.half_heat_factor
            * projected_terminal_covector
        )
        nonlinear_4_covector = self.time_step * RK4_ONE_SIXTH * projected_terminal_covector

        stage_4_covector = self.operators.project(
            self.operators.adjoint_linearized_nonlinear_hat(
                stage_4,
                nonlinear_4_covector,
            )
        )
        initial_covector += self.full_heat_factor * stage_4_covector
        nonlinear_3_covector += self.time_step * self.half_heat_factor * stage_4_covector

        stage_3_covector = self.operators.project(
            self.operators.adjoint_linearized_nonlinear_hat(
                stage_3,
                nonlinear_3_covector,
            )
        )
        initial_covector += self.half_heat_factor * stage_3_covector
        nonlinear_2_covector += RK4_HALF * self.time_step * stage_3_covector

        stage_2_covector = self.operators.project(
            self.operators.adjoint_linearized_nonlinear_hat(
                stage_2,
                nonlinear_2_covector,
            )
        )
        initial_covector += self.half_heat_factor * stage_2_covector
        nonlinear_1_covector += RK4_HALF * self.time_step * self.half_heat_factor * stage_2_covector

        initial_covector += self.operators.adjoint_linearized_nonlinear_hat(
            initial,
            nonlinear_1_covector,
        )
        projected_initial_covector = self.operators.project(
            np.asarray(initial_covector, dtype=np.complex128)
        )
        return (terminal, projected_initial_covector), stages
