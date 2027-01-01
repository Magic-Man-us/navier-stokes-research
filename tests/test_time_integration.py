from __future__ import annotations

from math import exp, log2, tau
from typing import Literal

import numpy as np
import pytest

import ns_persistence.time_integration as time_integration_module
from ns_persistence.diagnostics import (
    advective_cfl,
    build_g1_balance_ledger,
    composite_simpson_prefixes,
    compute_g1_diagnostic_sample,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import (
    FixedStepIntegrationConfig,
    G1DiagnosticSample,
    G1IntegrationConfig,
    G1SampleContext,
    ModeNetworkParameters,
    SpectralRunConfig,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import (
    FixedStepIntegratingFactorRK4,
    _integrating_factor_rk4_step,
)
from ns_persistence.types import (
    DerivativeRelativeError,
    EnergyInnerProduct,
    Enstrophy,
    FiniteDifferenceEpsilon,
    FourierFieldOperator,
    FourierVelocityField,
    G1RunKind,
    HelicitySign,
    IntegratingFactorPair,
    IntegrationStepCount,
    IntegrationStepFields,
    InvariantError,
    InvariantPassedFlag,
    StateTangentPair,
    TimeStep,
)

HEAT_TEST_VISCOSITY = 0.1
HEAT_TEST_FINAL_TIME = 0.2
INVISCID_GRID_SIZE = 24
INVISCID_FINAL_TIME = 0.2
MANUFACTURED_INITIAL_VALUE = 0.25
MANUFACTURED_FINAL_TIME = 0.5
MANUFACTURED_ORDER_THRESHOLD = 3.9
INVARIANT_ORDER_THRESHOLD = 3.5
INVARIANT_FLOOR_FACTOR = 256.0
NONLINEAR_EXERCISE_FRACTION = 1.0e-3
TAYLOR_GREEN_VISCOSITY = 0.01
TAYLOR_GREEN_TIME_STEP = 0.0025
UNIT_SIDE_LENGTH = 1.0
TANGENT_FINAL_TIME = 0.02
TANGENT_EPSILON = 1.0e-6
TANGENT_RELATIVE_TOLERANCE = 2.0e-8
NONLINEAR_TANGENT_FINAL_TIME = 0.04
NONLINEAR_TANGENT_GRID_SIZE = 16
NONLINEAR_TANGENT_ENSTROPHY: Enstrophy = 100.0
ADJOINT_RELATIVE_TOLERANCE = 1.0e-12
ADJOINT_MUTATION_FLOOR = 1.0e-10
ADJOINT_FINITE_DIFFERENCE_EPSILONS: tuple[FiniteDifferenceEpsilon, ...] = (
    1.0e-3,
    3.0e-4,
    1.0e-4,
    3.0e-5,
    1.0e-5,
)
ADJOINT_PRIMARY_EPSILON: FiniteDifferenceEpsilon = 1.0e-4
ADJOINT_ADJACENT_EPSILONS: tuple[FiniteDifferenceEpsilon, ...] = (3.0e-4, 3.0e-5)
ADJOINT_SCALAR_PRIMARY_TOLERANCE = 1.0e-6
ADJOINT_SCALAR_ADJACENT_TOLERANCE = 1.0e-5
FORWARD_PROJECTION_OUT_OF_MASK_MODE = 11

type ReverseFactorMutation = Literal[
    "add_stage_three_heat",
    "omit_stage_two_heat",
    "inverse_heat",
    "positive_heat",
]


def _heat_config() -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id="g1-heat-mode",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=12,
        viscosity=HEAT_TEST_VISCOSITY,
        side_length=tau,
        seed=0,
        final_time=HEAT_TEST_FINAL_TIME,
        time_step=0.1,
        step_count=2,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _heat_mode(integrator: FixedStepIntegratingFactorRK4) -> FourierVelocityField:
    velocity_hat = np.zeros(integrator.operators.velocity_shape, dtype=np.complex128)
    velocity_hat[1, 1, 0, 0] = 1.0j
    velocity_hat[1, -1, 0, 0] = -1.0j
    return velocity_hat


def _unit_shear_config() -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=12,
        viscosity=HEAT_TEST_VISCOSITY,
        side_length=UNIT_SIDE_LENGTH,
        seed=0,
        active_bandwidth=1,
        final_time=TANGENT_FINAL_TIME,
        time_step=0.01,
        step_count=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _unit_shear_hat(integrator: FixedStepIntegratingFactorRK4) -> FourierVelocityField:
    axis = np.linspace(0.0, UNIT_SIDE_LENGTH, integrator.operators.grid_size, endpoint=False)
    _, y, _ = np.meshgrid(axis, axis, axis, indexing="ij")
    zeros = np.zeros_like(y)
    velocity = np.stack([np.sin(tau * y), zeros, zeros])
    return integrator.operators.project(integrator.operators.forward(velocity))


def _sparse_unit_shear_hat(
    integrator: FixedStepIntegratingFactorRK4,
) -> FourierVelocityField:
    velocity_hat = np.zeros(integrator.operators.velocity_shape, dtype=np.complex128)
    velocity_hat[0, 0, 1, 0] = -0.5j
    velocity_hat[0, 0, -1, 0] = 0.5j
    return velocity_hat


def _frozen_projection_contamination(
    operators: SpectralOperators,
) -> FourierVelocityField:
    contamination_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    contamination_hat[:, 0, 0, 0] = (0.25, -0.5, 0.75)
    contamination_hat[0, 1, 0, 0] = 0.125
    contamination_hat[0, -1, 0, 0] = 0.125
    contamination_hat[1, FORWARD_PROJECTION_OUT_OF_MASK_MODE, 0, 0] = 0.2 + 0.1j
    contamination_hat[1, -FORWARD_PROJECTION_OUT_OF_MASK_MODE, 0, 0] = 0.2 - 0.1j
    operators.inverse_real(contamination_hat)
    return contamination_hat


def _heat_samples(
    integrator: FixedStepIntegratingFactorRK4,
) -> tuple[G1DiagnosticSample, ...]:
    state = _heat_mode(integrator)
    samples = [
        compute_g1_diagnostic_sample(
            integrator.operators,
            state,
            G1SampleContext(
                step_index=0,
                physical_time=0.0,
                maximum_stage_cfl=advective_cfl(
                    integrator.operators,
                    state,
                    integrator.time_step,
                ),
            ),
        )
    ]
    for step_index in range(1, integrator.config.step_count + 1):
        state, stages = integrator.step_with_stages(state)
        stage_cfl = max(
            advective_cfl(integrator.operators, stage, integrator.time_step) for stage in stages
        )
        samples.append(
            compute_g1_diagnostic_sample(
                integrator.operators,
                state,
                G1SampleContext(
                    step_index=step_index,
                    physical_time=step_index * integrator.time_step,
                    maximum_stage_cfl=stage_cfl,
                ),
            )
        )
    return tuple(samples)


def _inviscid_config(
    time_step: TimeStep,
    step_count: IntegrationStepCount,
) -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id=f"g1-inviscid-{step_count}",
        run_kind=G1RunKind.INVISCID_ORACLE,
        grid_size=INVISCID_GRID_SIZE,
        viscosity=0.0,
        side_length=tau,
        seed=0,
        active_bandwidth=1,
        final_time=INVISCID_FINAL_TIME,
        time_step=time_step,
        step_count=step_count,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _inviscid_initial_field() -> FourierVelocityField:
    generator_config = SpectralRunConfig(
        grid_size=INVISCID_GRID_SIZE,
        viscosity=0.01,
        side_length=tau,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )
    parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.2,
        new_mode_energy_share=0.4,
        relative_phase_radians=0.75,
        vertical_helicity=HelicitySign.POSITIVE,
        oblique_helicity=HelicitySign.NEGATIVE,
    )
    family = minimal_connected_rank_three_family(generator_config, parameters)
    return normalized_mode_network_hat(family)


def _integrate(
    integrator: FixedStepIntegratingFactorRK4,
    initial: FourierVelocityField,
) -> FourierVelocityField:
    state = initial
    for _ in range(integrator.config.step_count):
        state = integrator.step(state)
    return state


def _integrate_with_tangent(
    integrator: FixedStepIntegratingFactorRK4,
    initial: FourierVelocityField,
    direction: FourierVelocityField,
) -> StateTangentPair:
    state = initial
    tangent = direction
    for _ in range(integrator.config.step_count):
        (state, tangent), _ = integrator.step_with_tangent(state, tangent)
    return state, tangent


def _reverse_step_with_factor_mutation(
    integrator: FixedStepIntegratingFactorRK4,
    initial: FourierVelocityField,
    terminal_covector: FourierVelocityField,
    mutation: ReverseFactorMutation,
) -> FourierVelocityField:
    _, stages = integrator.step_with_stages(initial)
    initial_stage, stage_2, stage_3, stage_4 = stages
    if mutation == "positive_heat":
        heat_exponent = (
            integrator.config.viscosity
            * integrator.operators.wave_number_squared
            * integrator.time_step
        )
        reverse_half_heat = np.exp(0.5 * heat_exponent)
        reverse_full_heat = np.exp(heat_exponent)
    elif mutation == "inverse_heat":
        reverse_half_heat = np.reciprocal(integrator.half_heat_factor)
        reverse_full_heat = np.reciprocal(integrator.full_heat_factor)
    else:
        reverse_half_heat = integrator.half_heat_factor
        reverse_full_heat = integrator.full_heat_factor

    projected_terminal_covector = integrator.operators.project(terminal_covector)
    initial_covector = reverse_full_heat * projected_terminal_covector
    nonlinear_1_covector = (
        integrator.time_step
        * time_integration_module.RK4_ONE_SIXTH
        * reverse_full_heat
        * projected_terminal_covector
    )
    nonlinear_2_covector = (
        integrator.time_step
        * time_integration_module.RK4_ONE_SIXTH
        * time_integration_module.RK4_DOUBLE
        * reverse_half_heat
        * projected_terminal_covector
    )
    nonlinear_3_covector = nonlinear_2_covector.copy()
    nonlinear_4_covector = (
        integrator.time_step * time_integration_module.RK4_ONE_SIXTH * projected_terminal_covector
    )

    stage_4_covector = integrator.operators.project(
        integrator.operators.adjoint_linearized_nonlinear_hat(
            stage_4,
            nonlinear_4_covector,
        )
    )
    initial_covector += reverse_full_heat * stage_4_covector
    nonlinear_3_covector += integrator.time_step * reverse_half_heat * stage_4_covector

    stage_3_covector = integrator.operators.project(
        integrator.operators.adjoint_linearized_nonlinear_hat(
            stage_3,
            nonlinear_3_covector,
        )
    )
    initial_covector += reverse_half_heat * stage_3_covector
    stage_3_factor = reverse_half_heat if mutation == "add_stage_three_heat" else 1.0
    nonlinear_2_covector += (
        time_integration_module.RK4_HALF * integrator.time_step * stage_3_factor * stage_3_covector
    )

    stage_2_covector = integrator.operators.project(
        integrator.operators.adjoint_linearized_nonlinear_hat(
            stage_2,
            nonlinear_2_covector,
        )
    )
    initial_covector += reverse_half_heat * stage_2_covector
    stage_2_factor = 1.0 if mutation == "omit_stage_two_heat" else reverse_half_heat
    nonlinear_1_covector += (
        time_integration_module.RK4_HALF * integrator.time_step * stage_2_factor * stage_2_covector
    )
    initial_covector += integrator.operators.adjoint_linearized_nonlinear_hat(
        initial_stage,
        nonlinear_1_covector,
    )
    return integrator.operators.project(np.asarray(initial_covector, dtype=np.complex128))


def _nonlinear_tangent_config(
    time_step: TimeStep,
    step_count: IntegrationStepCount,
) -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=NONLINEAR_TANGENT_GRID_SIZE,
        viscosity=0.01,
        side_length=tau,
        seed=0,
        active_bandwidth=1,
        final_time=NONLINEAR_TANGENT_FINAL_TIME,
        time_step=time_step,
        step_count=step_count,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _nonlinear_tangent_fields(
    config: FixedStepIntegrationConfig,
) -> StateTangentPair:
    operators = SpectralOperators(config)
    initial_parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.2,
        new_mode_energy_share=0.4,
        relative_phase_radians=0.75,
        vertical_helicity=HelicitySign.POSITIVE,
        oblique_helicity=HelicitySign.NEGATIVE,
    )
    direction_parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.35,
        new_mode_energy_share=0.25,
        relative_phase_radians=1.25,
        vertical_helicity=HelicitySign.NEGATIVE,
        oblique_helicity=HelicitySign.POSITIVE,
    )
    initial_unit = normalized_mode_network_hat(
        minimal_connected_rank_three_family(config, initial_parameters)
    )
    direction_unit = normalized_mode_network_hat(
        minimal_connected_rank_three_family(config, direction_parameters)
    )
    initial_vorticity = operators.curl_hat(initial_unit)
    direction_vorticity = operators.curl_hat(direction_unit)
    initial_scale = np.sqrt(
        NONLINEAR_TANGENT_ENSTROPHY
        / (0.5 * operators.energy_inner_product(initial_vorticity, initial_vorticity))
    )
    direction_scale = np.sqrt(
        NONLINEAR_TANGENT_ENSTROPHY
        / (0.5 * operators.energy_inner_product(direction_vorticity, direction_vorticity))
    )
    initial = np.asarray(initial_scale * initial_unit, dtype=np.complex128)
    direction = np.asarray(direction_scale * direction_unit, dtype=np.complex128)
    return initial, direction


def _taylor_green_config() -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id="g1-tg-diagnostic",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=24,
        viscosity=TAYLOR_GREEN_VISCOSITY,
        side_length=tau,
        seed=0,
        final_time=0.1,
        time_step=TAYLOR_GREEN_TIME_STEP,
        step_count=40,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )


def _taylor_green_hat(operators: SpectralOperators) -> FourierVelocityField:
    axis = np.linspace(0.0, tau, operators.grid_size, endpoint=False)
    x, y, z = np.meshgrid(axis, axis, axis, indexing="ij")
    zeros = np.zeros_like(x)
    velocity = np.stack(
        [
            np.sin(x) * np.cos(y) * np.cos(z),
            -np.cos(x) * np.sin(y) * np.cos(z),
            zeros,
        ]
    )
    return operators.project(operators.forward(velocity))


def _identity(field: FourierVelocityField) -> FourierVelocityField:
    return np.asarray(field, dtype=np.complex128)


def _square(field: FourierVelocityField) -> FourierVelocityField:
    return np.asarray(field * field, dtype=np.complex128)


def _manufactured_terminal(time_step: TimeStep) -> EnergyInnerProduct:
    state = np.asarray([MANUFACTURED_INITIAL_VALUE], dtype=np.complex128)
    unit_factor = np.ones_like(state)
    step_count = round(MANUFACTURED_FINAL_TIME / time_step)
    nonlinear_operator: FourierFieldOperator = _square
    projector: FourierFieldOperator = _identity
    for _ in range(step_count):
        state, _ = _integrating_factor_rk4_step(
            state,
            time_step,
            (unit_factor, unit_factor),
            nonlinear_operator,
            projector,
        )
    return float(state.real[0])


def _order_or_floor_passes(
    defects: tuple[InvariantError, InvariantError, InvariantError],
    invariant_scale: InvariantError,
) -> InvariantPassedFlag:
    floor = INVARIANT_FLOOR_FACTOR * np.finfo(np.float64).eps * invariant_scale
    below_floor = tuple(defect <= floor for defect in defects)
    if all(below_floor):
        return True
    if any(below_floor):
        return False
    coarse_order = log2(defects[0] / defects[1])
    fine_order = log2(defects[1] / defects[2])
    return min(coarse_order, fine_order) >= INVARIANT_ORDER_THRESHOLD


def test_integrating_factor_rk4_matches_exact_heat_mode() -> None:
    integrator = FixedStepIntegratingFactorRK4(_heat_config())
    initial = _heat_mode(integrator)

    first = integrator.step(initial)
    final = integrator.step(first)
    expected = exp(-HEAT_TEST_VISCOSITY * HEAT_TEST_FINAL_TIME) * initial

    np.testing.assert_allclose(final, expected, rtol=2.0e-15, atol=2.0e-15)


def test_step_with_tangent_calls_five_argument_forward_core_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    integrator = FixedStepIntegratingFactorRK4(_unit_shear_config())
    initial = _unit_shear_hat(integrator)
    original_core = time_integration_module._integrating_factor_rk4_step
    invocation_count = 0

    def counted_core(
        velocity_hat: FourierVelocityField,
        time_step: TimeStep,
        integrating_factors: IntegratingFactorPair,
        nonlinear_operator: FourierFieldOperator,
        projector: FourierFieldOperator,
    ) -> IntegrationStepFields:
        nonlocal invocation_count
        invocation_count += 1
        return original_core(
            velocity_hat,
            time_step,
            integrating_factors,
            nonlinear_operator,
            projector,
        )

    monkeypatch.setattr(time_integration_module, "_integrating_factor_rk4_step", counted_core)

    integrator.step_with_tangent(initial, initial)

    assert invocation_count == 1


def test_tangent_step_matches_exact_unit_shear_heat_decay() -> None:
    integrator = FixedStepIntegratingFactorRK4(_unit_shear_config())
    initial = _unit_shear_hat(integrator)
    state, tangent = _integrate_with_tangent(integrator, initial, initial)
    expected = exp(-HEAT_TEST_VISCOSITY * tau**2 * TANGENT_FINAL_TIME) * initial

    np.testing.assert_allclose(state, expected, rtol=2.0e-15, atol=2.0e-15)
    np.testing.assert_allclose(tangent, expected, rtol=2.0e-15, atol=2.0e-15)


def test_unit_shear_sentinel_rejects_omitted_heat_factors() -> None:
    integrator = FixedStepIntegratingFactorRK4(_unit_shear_config())
    initial = _unit_shear_hat(integrator)
    integrator.half_heat_factor = np.ones_like(integrator.half_heat_factor)
    integrator.full_heat_factor = np.ones_like(integrator.full_heat_factor)
    state, tangent = _integrate_with_tangent(integrator, initial, initial)
    expected = exp(-HEAT_TEST_VISCOSITY * tau**2 * TANGENT_FINAL_TIME) * initial

    assert float(np.linalg.norm(state - expected)) > 1.0e-3
    assert float(np.linalg.norm(tangent - expected)) > 1.0e-3


def test_every_tangent_stage_matches_centered_forward_stage_derivatives() -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    direction = np.roll(initial, shift=1, axis=0)
    direction = integrator.operators.project(direction)
    cutoff = INVISCID_GRID_SIZE // 3
    direction[1, cutoff, 0, 0] = 1.0j
    direction[1, -cutoff, 0, 0] = -1.0j

    (terminal, terminal_tangent), stage_pairs = integrator.step_with_tangent(initial, direction)
    plus_terminal, plus_stages = integrator.step_with_stages(initial + TANGENT_EPSILON * direction)
    minus_terminal, minus_stages = integrator.step_with_stages(
        initial - TANGENT_EPSILON * direction
    )
    finite_difference_fields = tuple(
        (plus - minus) / (2.0 * TANGENT_EPSILON)
        for plus, minus in zip(
            (*plus_stages, plus_terminal),
            (*minus_stages, minus_terminal),
            strict=True,
        )
    )
    tangent_fields = (*(pair[1] for pair in stage_pairs), terminal_tangent)

    np.testing.assert_allclose(terminal, integrator.step(initial), rtol=0.0, atol=0.0)
    for tangent_field, finite_difference in zip(
        tangent_fields,
        finite_difference_fields,
        strict=True,
    ):
        np.testing.assert_allclose(
            tangent_field,
            finite_difference,
            rtol=TANGENT_RELATIVE_TOLERANCE,
            atol=1.0e-10,
        )
        numerator, denominator = integrator.operators.registered_divergence_norms(tangent_field)
        assert numerator <= 1.0e-12 * denominator
        assert np.count_nonzero(tangent_field[:, cutoff, :, :]) == 0
        assert np.count_nonzero(tangent_field[:, -cutoff, :, :]) == 0


def test_every_tangent_stage_projects_adversarial_tangent_actions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    direction = integrator.operators.project(np.roll(initial, shift=1, axis=0))
    cutoff = INVISCID_GRID_SIZE // 3
    contaminated_action = np.zeros(integrator.operators.velocity_shape, dtype=np.complex128)
    longitudinal_coefficient = 1.0 + 0.5j
    cutoff_coefficient = 2.0 - 0.75j
    contaminated_action[0, 1, 0, 0] = longitudinal_coefficient
    contaminated_action[0, -1, 0, 0] = np.conjugate(longitudinal_coefficient)
    contaminated_action[1, cutoff, 0, 0] = cutoff_coefficient
    contaminated_action[1, -cutoff, 0, 0] = np.conjugate(cutoff_coefficient)
    integrator.operators.inverse_real(contaminated_action)
    direction = np.asarray(direction + contaminated_action, dtype=np.complex128)

    def adversarial_tangent_action(
        _velocity_hat: FourierVelocityField,
        _direction_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        return contaminated_action.copy()

    monkeypatch.setattr(
        integrator.operators,
        "linearized_nonlinear_hat",
        adversarial_tangent_action,
    )
    (_, terminal_tangent), stage_pairs = integrator.step_with_tangent(initial, direction)

    assert (
        np.count_nonzero(contaminated_action[:, np.logical_not(integrator.operators.dealias_mask)])
        > 0
    )
    assert (
        float(
            np.linalg.norm(np.sum(integrator.operators.wave_numbers * contaminated_action, axis=0))
        )
        > 0.0
    )
    for tangent_field in (*(pair[1] for pair in stage_pairs), terminal_tangent):
        integrator.operators.inverse_real(tangent_field)
        numerator, denominator = integrator.operators.registered_divergence_norms(tangent_field)
        assert numerator <= 1.0e-12 * denominator
        assert (
            np.count_nonzero(tangent_field[:, np.logical_not(integrator.operators.dealias_mask)])
            == 0
        )


def test_tangent_stage_sentinels_reject_missing_nonlinear_action(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    direction = integrator.operators.project(np.roll(initial, shift=1, axis=0))

    def zero_nonlinear_tangent(
        velocity_hat: FourierVelocityField,
        direction_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        return np.zeros_like(direction_hat)

    monkeypatch.setattr(
        integrator.operators,
        "linearized_nonlinear_hat",
        zero_nonlinear_tangent,
    )
    (_, mutated_tangent), _ = integrator.step_with_tangent(initial, direction)
    plus = integrator.step(initial + TANGENT_EPSILON * direction)
    minus = integrator.step(initial - TANGENT_EPSILON * direction)
    centered = (plus - minus) / (2.0 * TANGENT_EPSILON)
    relative_error = float(
        np.linalg.norm(mutated_tangent - centered)
        / max(float(np.linalg.norm(mutated_tangent)), float(np.linalg.norm(centered)), 1.0e-30)
    )

    assert relative_error > 1.0e-5


def test_every_forward_projection_boundary_uses_the_projected_value() -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    contamination = _frozen_projection_contamination(integrator.operators)
    projected_contamination = integrator.operators.project(contamination)
    raw_boundaries: list[FourierVelocityField] = []
    unwitnessed_boundaries: list[FourierVelocityField] = []
    projected_boundaries: list[FourierVelocityField] = []

    def injecting_projector(field_hat: FourierVelocityField) -> FourierVelocityField:
        boundary_index = len(raw_boundaries)
        witness_mode = boundary_index + 1
        witness_coefficient = 0.03125 * (boundary_index + 1)
        witness = np.zeros_like(field_hat)
        witness[0, 0, 0, witness_mode] = witness_coefficient
        witness[0, 0, 0, -witness_mode] = witness_coefficient
        unwitnessed_boundary = integrator.operators.project(field_hat)
        raw_boundary = np.asarray(
            field_hat + contamination + witness,
            dtype=np.complex128,
        )
        projected_boundary = integrator.operators.project(raw_boundary)
        raw_boundaries.append(raw_boundary)
        unwitnessed_boundaries.append(unwitnessed_boundary)
        projected_boundaries.append(projected_boundary)
        return projected_boundary

    terminal, stages = _integrating_factor_rk4_step(
        initial,
        integrator.time_step,
        (integrator.half_heat_factor, integrator.full_heat_factor),
        integrator.operators.nonlinear_hat,
        injecting_projector,
    )
    retained_boundaries = (*stages, terminal)

    assert np.count_nonzero(contamination) > 0
    assert np.count_nonzero(projected_contamination) == 0
    assert len(raw_boundaries) == 5
    assert len(unwitnessed_boundaries) == len(retained_boundaries)
    assert len(projected_boundaries) == len(retained_boundaries)
    for raw_boundary, unwitnessed_boundary, projected_boundary, retained_boundary in zip(
        raw_boundaries,
        unwitnessed_boundaries,
        projected_boundaries,
        retained_boundaries,
        strict=True,
    ):
        np.testing.assert_array_equal(retained_boundary, projected_boundary)
        assert float(np.linalg.norm(retained_boundary - raw_boundary)) > 0.1
        assert float(np.linalg.norm(projected_boundary - unwitnessed_boundary)) > 0.01
        numerator, denominator = integrator.operators.registered_divergence_norms(retained_boundary)
        assert numerator <= 1.0e-12 * max(denominator, 1.0e-30)
        assert np.count_nonzero(retained_boundary[:, 0, 0, 0]) == 0
        assert (
            np.count_nonzero(
                retained_boundary[:, np.logical_not(integrator.operators.dealias_mask)]
            )
            == 0
        )
        integrator.operators.inverse_real(retained_boundary)


def test_one_step_adjoint_matches_tangent_and_scalar_forward_difference() -> None:
    config = _nonlinear_tangent_config(0.01, 4)
    integrator = FixedStepIntegratingFactorRK4(config)
    initial, direction = _nonlinear_tangent_fields(config)
    terminal_covector = integrator.operators.project(np.roll(direction, shift=1, axis=0))

    (terminal, tangent_terminal), tangent_stages = integrator.step_with_tangent(
        initial,
        direction,
    )
    (adjoint_terminal, initial_covector), adjoint_stages = integrator.step_with_adjoint(
        initial,
        terminal_covector,
    )
    tangent_pairing = integrator.operators.energy_inner_product(
        terminal_covector,
        tangent_terminal,
    )
    adjoint_pairing = integrator.operators.energy_inner_product(
        initial_covector,
        direction,
    )
    tangent_action_scale = np.sqrt(
        integrator.operators.energy_inner_product(tangent_terminal, tangent_terminal)
        * integrator.operators.energy_inner_product(terminal_covector, terminal_covector)
    )
    adjoint_action_scale = np.sqrt(
        integrator.operators.energy_inner_product(direction, direction)
        * integrator.operators.energy_inner_product(initial_covector, initial_covector)
    )
    pairing_scale = max(
        abs(tangent_pairing),
        abs(adjoint_pairing),
        float(tangent_action_scale),
        float(adjoint_action_scale),
        1.0e-30,
    )
    scalar_errors: list[tuple[FiniteDifferenceEpsilon, DerivativeRelativeError]] = []
    for epsilon in ADJOINT_FINITE_DIFFERENCE_EPSILONS:
        plus = integrator.step(initial + epsilon * direction)
        minus = integrator.step(initial - epsilon * direction)
        scalar_difference = integrator.operators.energy_inner_product(
            terminal_covector,
            (plus - minus) / (2.0 * epsilon),
        )
        scalar_denominator = max(
            abs(scalar_difference),
            abs(adjoint_pairing),
            1.0e-30,
        )
        scalar_errors.append(
            (
                epsilon,
                float(abs(scalar_difference - adjoint_pairing) / scalar_denominator),
            )
        )
    primary_error = next(
        error for epsilon, error in scalar_errors if epsilon == ADJOINT_PRIMARY_EPSILON
    )
    adjacent_errors = tuple(
        error for epsilon, error in scalar_errors if epsilon in ADJOINT_ADJACENT_EPSILONS
    )

    np.testing.assert_array_equal(adjoint_terminal, terminal)
    for adjoint_stage, tangent_stage in zip(
        adjoint_stages,
        (pair[0] for pair in tangent_stages),
        strict=True,
    ):
        np.testing.assert_array_equal(adjoint_stage, tangent_stage)
    assert min(abs(tangent_pairing), abs(adjoint_pairing)) > 1.0e-10 * pairing_scale
    assert abs(tangent_pairing - adjoint_pairing) <= (ADJOINT_RELATIVE_TOLERANCE * pairing_scale)
    assert primary_error <= ADJOINT_SCALAR_PRIMARY_TOLERANCE
    assert len(adjacent_errors) == len(ADJOINT_ADJACENT_EPSILONS)
    assert min(adjacent_errors) <= ADJOINT_SCALAR_ADJACENT_TOLERANCE


def test_sparse_unit_shear_adjoint_matches_exact_heat_gradient() -> None:
    integrator = FixedStepIntegratingFactorRK4(_unit_shear_config())
    initial = _sparse_unit_shear_hat(integrator)
    expected_terminal = integrator.full_heat_factor * initial
    terminal_covector = integrator.operators.wave_number_squared * expected_terminal

    (terminal, initial_covector), _ = integrator.step_with_adjoint(
        initial,
        terminal_covector,
    )
    expected_initial_covector = integrator.full_heat_factor * terminal_covector
    positive_heat_gradient = np.reciprocal(integrator.full_heat_factor) * terminal_covector
    expected_pairing = (
        2.0 * np.pi**2 * exp(-2.0 * HEAT_TEST_VISCOSITY * tau**2 * integrator.time_step)
    )

    np.testing.assert_allclose(terminal, expected_terminal, rtol=2.0e-15, atol=2.0e-15)
    np.testing.assert_allclose(
        initial_covector,
        expected_initial_covector,
        rtol=2.0e-15,
        atol=2.0e-15,
    )
    assert integrator.operators.energy_inner_product(
        initial,
        initial_covector,
    ) == pytest.approx(expected_pairing, rel=2.0e-15, abs=2.0e-15)
    assert float(np.linalg.norm(initial_covector - positive_heat_gradient)) > 1.0e-4


def test_adjoint_is_linear_in_the_terminal_covector() -> None:
    config = _nonlinear_tangent_config(0.01, 4)
    integrator = FixedStepIntegratingFactorRK4(config)
    initial, first_covector = _nonlinear_tangent_fields(config)
    second_covector = integrator.operators.project(np.roll(initial, shift=1, axis=0))
    scalar = -0.375
    combined_covector = np.asarray(
        first_covector + scalar * second_covector,
        dtype=np.complex128,
    )

    (_, combined_initial), _ = integrator.step_with_adjoint(initial, combined_covector)
    (_, first_initial), _ = integrator.step_with_adjoint(initial, first_covector)
    (_, second_initial), _ = integrator.step_with_adjoint(initial, second_covector)
    expected = np.asarray(first_initial + scalar * second_initial, dtype=np.complex128)

    np.testing.assert_allclose(
        combined_initial,
        expected,
        rtol=ADJOINT_RELATIVE_TOLERANCE,
        atol=1.0e-12,
    )


@pytest.mark.parametrize(
    "mutation",
    (
        "add_stage_three_heat",
        "omit_stage_two_heat",
        "inverse_heat",
        "positive_heat",
    ),
)
def test_reverse_factor_mutations_are_detected(mutation: ReverseFactorMutation) -> None:
    config = _nonlinear_tangent_config(0.01, 4)
    integrator = FixedStepIntegratingFactorRK4(config)
    initial, direction = _nonlinear_tangent_fields(config)
    terminal_covector = integrator.operators.project(np.roll(direction, shift=1, axis=0))
    (_, expected), _ = integrator.step_with_adjoint(initial, terminal_covector)

    mutated = _reverse_step_with_factor_mutation(
        integrator,
        initial,
        terminal_covector,
        mutation,
    )
    relative_difference = float(
        np.linalg.norm(mutated - expected)
        / max(float(np.linalg.norm(mutated)), float(np.linalg.norm(expected)), 1.0e-30)
    )

    assert relative_difference > ADJOINT_MUTATION_FLOOR


def test_every_reverse_nonlinear_action_is_projected_immediately(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    cutoff = INVISCID_GRID_SIZE // 3
    contamination = np.zeros(integrator.operators.velocity_shape, dtype=np.complex128)
    contamination[:, 0, 0, 0] = (0.25, -0.5, 0.75)
    contamination[0, 1, 0, 0] = 0.125
    contamination[0, -1, 0, 0] = 0.125
    contamination[1, cutoff, 0, 0] = 0.2 + 0.1j
    contamination[1, -cutoff, 0, 0] = 0.2 - 0.1j
    integrator.operators.inverse_real(contamination)
    terminal_covector = contamination.copy()
    original_project = integrator.operators.project
    projected_contamination = original_project(contamination)
    projection_pending = False
    project_call_count = 0
    boundary_violations = 0
    action_count = 0
    project_calls_before_actions: list[int] = []
    projected_actions: list[FourierVelocityField] = []

    def zero_nonlinear(state_hat: FourierVelocityField) -> FourierVelocityField:
        return np.zeros_like(state_hat)

    def adversarial_adjoint_action(
        _state_hat: FourierVelocityField,
        _covector_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        nonlocal action_count, boundary_violations, projection_pending
        action_count += 1
        project_calls_before_actions.append(project_call_count)
        if projection_pending:
            boundary_violations += 1
        projection_pending = True
        return contamination.copy()

    def recording_project(field_hat: FourierVelocityField) -> FourierVelocityField:
        nonlocal project_call_count, projection_pending
        project_call_count += 1
        projected = original_project(field_hat)
        if projection_pending:
            projected_actions.append(projected)
            projection_pending = False
        return projected

    monkeypatch.setattr(integrator.operators, "nonlinear_hat", zero_nonlinear)
    monkeypatch.setattr(
        integrator.operators,
        "adjoint_linearized_nonlinear_hat",
        adversarial_adjoint_action,
    )
    monkeypatch.setattr(integrator.operators, "project", recording_project)

    (_, initial_covector), _ = integrator.step_with_adjoint(initial, terminal_covector)

    assert np.count_nonzero(contamination) > 0
    assert np.count_nonzero(projected_contamination) == 0
    assert action_count == 4
    assert project_calls_before_actions == [6, 7, 8, 9]
    assert project_call_count == 10
    assert boundary_violations == 0
    assert projection_pending is False
    assert len(projected_actions) == action_count
    assert all(np.count_nonzero(projected) == 0 for projected in projected_actions)
    assert np.count_nonzero(initial_covector) == 0


def test_nonlinear_state_and_tangent_have_fourth_order_temporal_convergence() -> None:
    schedules: tuple[tuple[TimeStep, IntegrationStepCount], ...] = (
        (0.01, 4),
        (0.005, 8),
        (0.0025, 16),
        (0.00125, 32),
    )
    configurations = tuple(
        _nonlinear_tangent_config(time_step, step_count) for time_step, step_count in schedules
    )
    initial, direction = _nonlinear_tangent_fields(configurations[-1])
    terminals = tuple(
        _integrate_with_tangent(
            FixedStepIntegratingFactorRK4(config),
            initial,
            direction,
        )
        for config in configurations
    )
    reference_state, reference_tangent = terminals[-1]

    for component_index, reference in enumerate((reference_state, reference_tangent)):
        errors = tuple(
            float(np.linalg.norm(terminal[component_index] - reference))
            for terminal in terminals[:-1]
        )
        assert log2(errors[0] / errors[1]) >= INVARIANT_ORDER_THRESHOLD
        assert log2(errors[1] / errors[2]) >= INVARIANT_ORDER_THRESHOLD
        assert errors[2] / float(np.linalg.norm(reference)) <= 1.0e-6


def test_heat_mode_integrated_budgets_close_and_reject_palinstrophy_factor_mutation() -> None:
    config = _heat_config()
    integrator = FixedStepIntegratingFactorRK4(config)
    samples = _heat_samples(integrator)

    ledger = build_g1_balance_ledger(config, samples)
    mutated_samples = tuple(
        G1DiagnosticSample.model_validate(
            {
                **sample.model_dump(),
                "palinstrophy": 2.0 * sample.palinstrophy,
            },
            strict=True,
        )
        for sample in samples
    )
    mutated = build_g1_balance_ledger(config, mutated_samples)

    assert ledger.prefixes[-1].kinetic_energy_residual < 1.0e-5
    assert ledger.prefixes[-1].enstrophy_residual < 1.0e-5
    assert mutated.prefixes[-1].enstrophy_residual > 0.49


def test_taylor_green_diagnostics_freeze_every_factor_and_sign() -> None:
    integrator = FixedStepIntegratingFactorRK4(_taylor_green_config())
    initial = _taylor_green_hat(integrator.operators)
    sample = compute_g1_diagnostic_sample(
        integrator.operators,
        initial,
        G1SampleContext(
            step_index=0,
            physical_time=0.0,
            maximum_stage_cfl=advective_cfl(
                integrator.operators,
                initial,
                TAYLOR_GREEN_TIME_STEP,
            ),
        ),
    )
    expected_lu_denominator = (
        27.0 / (8.0 * np.pi**4 * TAYLOR_GREEN_VISCOSITY**3) * sample.enstrophy**3
    )

    assert sample.kinetic_energy == pytest.approx(np.pi**3, rel=1.0e-14)
    assert sample.enstrophy == pytest.approx(3.0 * np.pi**3, rel=1.0e-14)
    assert sample.helicity == pytest.approx(0.0, abs=1.0e-14)
    assert sample.kinetic_energy_derivative == pytest.approx(
        -2.0 * TAYLOR_GREEN_VISCOSITY * sample.enstrophy,
        rel=1.0e-13,
    )
    assert sample.enstrophy_derivative_fourier == pytest.approx(
        sample.enstrophy_derivative_direct,
        rel=1.0e-13,
        abs=1.0e-13,
    )
    assert sample.outside_initial_shell_enstrophy_fraction == pytest.approx(
        0.0,
        abs=1.0e-15,
    )
    assert sample.lu_doering_ratio == pytest.approx(
        sample.enstrophy_derivative_fourier / expected_lu_denominator,
        rel=1.0e-15,
    )


def test_inviscid_diagnostics_omit_lu_doering_ratio() -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    sample = compute_g1_diagnostic_sample(
        integrator.operators,
        initial,
        G1SampleContext(
            step_index=0,
            physical_time=0.0,
            maximum_stage_cfl=advective_cfl(integrator.operators, initial, 0.01),
        ),
    )

    assert sample.lu_doering_ratio is None
    assert sample.outside_initial_shell_enstrophy_fraction is None


def test_composite_simpson_prefixes_are_exact_for_cubic_endpoint_data() -> None:
    time_step = 0.125
    times = tuple(index * time_step for index in range(9))
    values = tuple(time**3 - 2.0 * time + 4.0 for time in times)

    integrals = composite_simpson_prefixes(values, time_step)

    expected = tuple(
        0.25 * times[index] ** 4 - times[index] ** 2 + 4.0 * times[index]
        for index in range(2, len(times), 2)
    )
    assert integrals == pytest.approx(expected, rel=1.0e-15, abs=1.0e-15)


def test_composite_simpson_rejects_nonprefix_endpoint_series() -> None:
    with pytest.raises(ValueError, match="odd length"):
        composite_simpson_prefixes((1.0, 2.0, 3.0, 4.0), 0.1)


def test_integrating_factor_rk4_has_fourth_order_nonlinear_convergence() -> None:
    exact = MANUFACTURED_INITIAL_VALUE / (
        1.0 - MANUFACTURED_INITIAL_VALUE * MANUFACTURED_FINAL_TIME
    )
    coarse_error = abs(_manufactured_terminal(0.1) - exact)
    medium_error = abs(_manufactured_terminal(0.05) - exact)
    fine_error = abs(_manufactured_terminal(0.025) - exact)

    assert log2(coarse_error / medium_error) >= MANUFACTURED_ORDER_THRESHOLD
    assert log2(medium_error / fine_error) >= MANUFACTURED_ORDER_THRESHOLD


def test_inviscid_flow_preserves_energy_and_nonzero_helicity_by_order_or_floor() -> None:
    initial = _inviscid_initial_field()
    coarse_integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    medium_integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.005, 40))
    fine_integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.0025, 80))
    operators = fine_integrator.operators

    initial_energy = 0.5 * operators.energy_inner_product(initial, initial)
    initial_helicity = operators.energy_inner_product(initial, operators.curl_hat(initial))
    nonlinear_norm = float(np.linalg.norm(operators.nonlinear_hat(initial)))

    coarse = _integrate(coarse_integrator, initial)
    medium = _integrate(medium_integrator, initial)
    fine = _integrate(fine_integrator, initial)
    energy_defects: tuple[InvariantError, InvariantError, InvariantError] = (
        abs(0.5 * operators.energy_inner_product(coarse, coarse) - initial_energy),
        abs(0.5 * operators.energy_inner_product(medium, medium) - initial_energy),
        abs(0.5 * operators.energy_inner_product(fine, fine) - initial_energy),
    )
    helicity_defects: tuple[InvariantError, InvariantError, InvariantError] = (
        abs(operators.energy_inner_product(coarse, operators.curl_hat(coarse)) - initial_helicity),
        abs(operators.energy_inner_product(medium, operators.curl_hat(medium)) - initial_helicity),
        abs(operators.energy_inner_product(fine, operators.curl_hat(fine)) - initial_helicity),
    )

    assert abs(initial_helicity) > INVARIANT_FLOOR_FACTOR * np.finfo(np.float64).eps
    assert nonlinear_norm > NONLINEAR_EXERCISE_FRACTION * float(np.linalg.norm(initial))
    assert _order_or_floor_passes(energy_defects, initial_energy)
    assert _order_or_floor_passes(helicity_defects, abs(initial_helicity))


def test_every_rk_stage_is_projected_hermitian_and_strictly_dealiased() -> None:
    integrator = FixedStepIntegratingFactorRK4(_inviscid_config(0.01, 20))
    initial = _inviscid_initial_field()
    cutoff = INVISCID_GRID_SIZE // 3
    initial[1, cutoff, 0, 0] = 1.0j
    initial[1, -cutoff, 0, 0] = -1.0j

    terminal, stages = integrator.step_with_stages(initial)
    for field in (*stages, terminal):
        numerator, denominator = integrator.operators.registered_divergence_norms(field)
        integrator.operators.inverse_real(field)
        assert numerator <= 1.0e-12 * denominator
        assert np.count_nonzero(field[:, cutoff, :, :]) == 0
        assert np.count_nonzero(field[:, -cutoff, :, :]) == 0
