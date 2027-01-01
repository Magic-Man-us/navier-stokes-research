from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import pytest

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.models import SpectralRunConfig, ViabilitySearchConfig
from ns_persistence.optimizers import generate_candidate_velocity_hat
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    DerivativeRelativeError,
    EnergyInnerProduct,
    FiniteDifferenceEpsilon,
    FourierVelocityField,
    GridSize,
    PhysicalVelocityField,
    RandomSeed,
    StateTangentPair,
)

type LinearizedTangentMutation = Callable[
    [SpectralOperators, FourierVelocityField, FourierVelocityField],
    FourierVelocityField,
]
type AdjointNonlinearMutation = Callable[
    [SpectralOperators, FourierVelocityField, FourierVelocityField],
    FourierVelocityField,
]
type TangentInputContaminator = Callable[
    [FourierVelocityField, FourierVelocityField, FourierVelocityField],
    StateTangentPair,
]
type AdjointInputPair = tuple[FourierVelocityField, FourierVelocityField]
type AdjointInputContaminator = Callable[
    [FourierVelocityField, FourierVelocityField, FourierVelocityField],
    AdjointInputPair,
]
type AdjointTermPair = tuple[FourierVelocityField, FourierVelocityField]
type SpectralEnergyNorm = float

GRID_SIZE = 24
ABSOLUTE_TOLERANCE = 1.0e-12
RELATIVE_TOLERANCE = 1.0e-12
HIGH_AMPLITUDE = 1.0e9
RELATIVE_VIOLATION_FACTOR = 4.0
SWEEP_GRID_SIZE = 50
SWEEP_SEED = 1000
SWEEP_ENERGY_CAP = 1_000_000.0
SWEEP_TOLERANCE = 1.0e-10
JVP_EPSILONS: tuple[FiniteDifferenceEpsilon, ...] = (1.0e-3, 3.0e-4, 1.0e-4, 3.0e-5, 1.0e-5)
JVP_SWEEP_TOLERANCE = 1.0e-9
JVP_PRIMARY_TOLERANCE = 1.0e-10
MINIMUM_NORM_DENOMINATOR = 1.0e-30
INPUT_PROJECTION_MUTATION_FLOOR = 1.0e-3
STRICT_CUTOFF_CONTAMINATION_AMPLITUDE = 100.0
ADJOINT_PRIMARY_EPSILON = 1.0e-4
ADJOINT_ADJACENT_EPSILONS: tuple[FiniteDifferenceEpsilon, ...] = (3.0e-4, 3.0e-5)
ADJOINT_PAIRING_TOLERANCE = 1.0e-12
ADJOINT_SCALAR_DIFFERENCE_TOLERANCE = 1.0e-6
ADJOINT_ADJACENT_SCALAR_DIFFERENCE_TOLERANCE = 1.0e-5
ADJOINT_NONDEGENERACY_FLOOR = 1.0e-10
ADJOINT_MUTATION_FLOOR = 1.0e-6
ADJOINT_OUT_OF_MASK_MODE = 11


def run_config(grid_size: GridSize = GRID_SIZE) -> SpectralRunConfig:
    return SpectralRunConfig.model_validate_json(
        f"""{{
            "grid_size": {grid_size},
            "viscosity": 0.01,
            "side_length": 6.283185307179586,
            "seed": 7,
            "active_bandwidth": 3,
            "absolute_tolerance": {ABSOLUTE_TOLERANCE},
            "relative_tolerance": {RELATIVE_TOLERANCE}
        }}"""
    )


def adversarial_alias_fixture(operators: SpectralOperators) -> FourierVelocityField:
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    first_mode = (8, 1, 0)
    second_mode = (8, 0, 1)
    first_vector = np.array([0.5, -4.0, 0.0], dtype=np.complex128)
    second_vector = np.array([0.5, 0.0, -4.0], dtype=np.complex128)

    for mode, vector in ((first_mode, first_vector), (second_mode, second_vector)):
        index = tuple(component % operators.grid_size for component in mode)
        negative_index = tuple((-component) % operators.grid_size for component in mode)
        velocity_hat[:, index[0], index[1], index[2]] = vector
        velocity_hat[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(
            vector
        )

    return velocity_hat


def seeded_physical_field(operators: SpectralOperators) -> PhysicalVelocityField:
    random = np.random.default_rng(operators.config.seed)
    return np.asarray(random.standard_normal(operators.velocity_shape), dtype=np.float64)


def negative_mode_view(field: FourierVelocityField) -> FourierVelocityField:
    negative_indices = (-np.arange(field.shape[1])) % field.shape[1]
    reflected: npt.NDArray[np.complex128] = np.take(field, negative_indices, axis=1)
    reflected = np.take(reflected, negative_indices, axis=2)
    reflected = np.take(reflected, negative_indices, axis=3)
    return reflected


def exactly_hermitian_hat(operators: SpectralOperators) -> FourierVelocityField:
    velocity_hat = operators.forward(seeded_physical_field(operators))
    return np.asarray(
        0.5 * (velocity_hat + np.conjugate(negative_mode_view(velocity_hat))),
        dtype=np.complex128,
    )


def relative_field_error(
    left: FourierVelocityField,
    right: FourierVelocityField,
) -> DerivativeRelativeError:
    denominator = max(
        float(np.linalg.norm(left)),
        float(np.linalg.norm(right)),
        MINIMUM_NORM_DENOMINATOR,
    )
    return float(np.linalg.norm(left - right) / denominator)


def independently_seeded_velocity_hat(
    operators: SpectralOperators,
    seed: RandomSeed,
) -> FourierVelocityField:
    random = np.random.default_rng(seed)
    velocity = np.asarray(random.standard_normal(operators.velocity_shape), dtype=np.float64)
    return operators.project(operators.forward(velocity))


def physical_cross(
    left: PhysicalVelocityField,
    right: PhysicalVelocityField,
) -> PhysicalVelocityField:
    return np.stack(
        [
            left[1] * right[2] - left[2] * right[1],
            left[2] * right[0] - left[0] * right[2],
            left[0] * right[1] - left[1] * right[0],
        ]
    )


def linearized_product_without_input_projection(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    velocity = operators.inverse_real(velocity_hat)
    vorticity = operators.inverse_real(operators.curl_hat(velocity_hat))
    direction = operators.inverse_real(direction_hat)
    direction_vorticity = operators.inverse_real(operators.curl_hat(direction_hat))
    return operators.project(
        operators.forward(
            physical_cross(direction, vorticity) + physical_cross(velocity, direction_vorticity)
        )
    )


def unprojected_velocity_mutant(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    return linearized_product_without_input_projection(
        operators,
        velocity_hat,
        operators.project(direction_hat),
    )


def unprojected_direction_mutant(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    return linearized_product_without_input_projection(
        operators,
        operators.project(velocity_hat),
        direction_hat,
    )


def contaminate_velocity_input(
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
    contamination_hat: FourierVelocityField,
) -> StateTangentPair:
    return np.asarray(velocity_hat + contamination_hat, dtype=np.complex128), direction_hat


def contaminate_direction_input(
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
    contamination_hat: FourierVelocityField,
) -> StateTangentPair:
    return velocity_hat, np.asarray(direction_hat + contamination_hat, dtype=np.complex128)


def strict_cutoff_contamination(
    operators: SpectralOperators,
) -> FourierVelocityField:
    cutoff = operators.grid_size // 3
    contamination_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    coefficient = STRICT_CUTOFF_CONTAMINATION_AMPLITUDE * np.array(
        [0.0, 1.0 + 0.5j, -0.25 + 0.75j],
        dtype=np.complex128,
    )
    contamination_hat[:, cutoff, 0, 0] = coefficient
    contamination_hat[:, -cutoff, 0, 0] = np.conjugate(coefficient)
    return contamination_hat


def one_cross_term_mutant(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_velocity = operators.project(velocity_hat)
    projected_direction = operators.project(direction_hat)
    direction = operators.inverse_real(projected_direction)
    vorticity = operators.inverse_real(operators.curl_hat(projected_velocity))
    first_cross_term = physical_cross(direction, vorticity)
    return operators.project(operators.forward(first_cross_term))


def other_cross_term_mutant(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_velocity = operators.project(velocity_hat)
    projected_direction = operators.project(direction_hat)
    velocity = operators.inverse_real(projected_velocity)
    direction_vorticity = operators.inverse_real(operators.curl_hat(projected_direction))
    second_cross_term = physical_cross(velocity, direction_vorticity)
    return operators.project(operators.forward(second_cross_term))


def adjoint_terms_without_input_projection(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> AdjointTermPair:
    state = operators.inverse_real(state_hat)
    covector = operators.inverse_real(covector_hat)
    vorticity = operators.inverse_real(operators.curl_hat(state_hat))
    vorticity_cross_covector = operators.forward(physical_cross(vorticity, covector))
    covector_cross_state = operators.forward(physical_cross(covector, state))
    return vorticity_cross_covector, operators.curl_hat(covector_cross_state)


def reversed_first_cross_adjoint_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_state = operators.project(state_hat)
    projected_covector = operators.project(covector_hat)
    state = operators.inverse_real(projected_state)
    covector = operators.inverse_real(projected_covector)
    vorticity = operators.inverse_real(operators.curl_hat(projected_state))
    reversed_first_term = operators.forward(physical_cross(covector, vorticity))
    second_term = operators.curl_hat(operators.forward(physical_cross(covector, state)))
    return operators.project(reversed_first_term + second_term)


def reversed_second_cross_adjoint_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_state = operators.project(state_hat)
    projected_covector = operators.project(covector_hat)
    state = operators.inverse_real(projected_state)
    covector = operators.inverse_real(projected_covector)
    vorticity = operators.inverse_real(operators.curl_hat(projected_state))
    first_term = operators.forward(physical_cross(vorticity, covector))
    reversed_second_term = operators.curl_hat(operators.forward(physical_cross(state, covector)))
    return operators.project(first_term + reversed_second_term)


def wrong_curl_transpose_sign_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_state = operators.project(state_hat)
    projected_covector = operators.project(covector_hat)
    state = operators.inverse_real(projected_state)
    covector = operators.inverse_real(projected_covector)
    vorticity = operators.inverse_real(operators.curl_hat(projected_state))
    first_term = operators.forward(physical_cross(vorticity, covector))
    second_term = operators.curl_hat(operators.forward(physical_cross(covector, state)))
    return operators.project(first_term - second_term)


def unprojected_state_adjoint_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    first_term, second_term = adjoint_terms_without_input_projection(
        operators,
        state_hat,
        operators.project(covector_hat),
    )
    return operators.project(first_term + second_term)


def unprojected_covector_adjoint_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    first_term, second_term = adjoint_terms_without_input_projection(
        operators,
        operators.project(state_hat),
        covector_hat,
    )
    return operators.project(first_term + second_term)


def unprojected_output_adjoint_mutant(
    operators: SpectralOperators,
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
) -> FourierVelocityField:
    first_term, second_term = adjoint_terms_without_input_projection(
        operators,
        operators.project(state_hat),
        operators.project(covector_hat),
    )
    return np.asarray(first_term + second_term, dtype=np.complex128)


def contaminate_adjoint_state(
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
    contamination_hat: FourierVelocityField,
) -> AdjointInputPair:
    return np.asarray(state_hat + contamination_hat, dtype=np.complex128), covector_hat


def contaminate_adjoint_covector(
    state_hat: FourierVelocityField,
    covector_hat: FourierVelocityField,
    contamination_hat: FourierVelocityField,
) -> AdjointInputPair:
    return state_hat, np.asarray(covector_hat + contamination_hat, dtype=np.complex128)


def adjoint_projection_contamination(
    operators: SpectralOperators,
) -> FourierVelocityField:
    contamination_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    contamination_hat[:, 0, 0, 0] = np.array(
        [0.25, -0.5, 0.75],
        dtype=np.complex128,
    )
    contamination_hat[0, 1, 0, 0] = 0.125
    contamination_hat[0, -1, 0, 0] = 0.125
    contamination_hat[1, ADJOINT_OUT_OF_MASK_MODE, 0, 0] = 0.2 + 0.1j
    contamination_hat[1, -ADJOINT_OUT_OF_MASK_MODE, 0, 0] = 0.2 - 0.1j
    return contamination_hat


def energy_norm(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> SpectralEnergyNorm:
    return float(np.sqrt(operators.energy_inner_product(velocity_hat, velocity_hat)))


def pairing_relative_error(
    left_pairing: EnergyInnerProduct,
    right_pairing: EnergyInnerProduct,
    left_scale: SpectralEnergyNorm,
    right_scale: SpectralEnergyNorm,
) -> DerivativeRelativeError:
    return float(
        abs(left_pairing - right_pairing)
        / pairing_scale(left_pairing, right_pairing, left_scale, right_scale)
    )


def pairing_scale(
    left_pairing: EnergyInnerProduct,
    right_pairing: EnergyInnerProduct,
    left_scale: SpectralEnergyNorm,
    right_scale: SpectralEnergyNorm,
) -> SpectralEnergyNorm:
    return max(
        abs(left_pairing),
        abs(right_pairing),
        left_scale,
        right_scale,
        MINIMUM_NORM_DENOMINATOR,
    )


def scalar_difference_relative_error(
    finite_difference: EnergyInnerProduct,
    reference: EnergyInnerProduct,
) -> DerivativeRelativeError:
    denominator = max(
        abs(finite_difference),
        abs(reference),
        MINIMUM_NORM_DENOMINATOR,
    )
    return float(abs(finite_difference - reference) / denominator)


def test_strict_cutoff_removes_divisible_by_three_alias() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = adversarial_alias_fixture(operators)
    target_index = ((-8) % GRID_SIZE, 1, 1)

    nonlinear_hat = operators.nonlinear_hat(velocity_hat)

    target_coefficient = nonlinear_hat[:, target_index[0], target_index[1], target_index[2]]
    assert np.linalg.norm(target_coefficient) == 0.0


def test_projection_preserves_real_divergence_free_zero_mean_field() -> None:
    operators = SpectralOperators(run_config())
    projected = operators.project(operators.forward(seeded_physical_field(operators)))

    divergence = np.sum(operators.wave_numbers * projected, axis=0)
    hermitian_error = np.max(np.abs(projected - np.conjugate(negative_mode_view(projected))))

    assert np.max(np.abs(divergence)) < ABSOLUTE_TOLERANCE
    assert np.max(np.abs(projected[:, 0, 0, 0])) == 0.0
    assert hermitian_error < ABSOLUTE_TOLERANCE


def test_registered_divergence_norm_includes_transverse_components() -> None:
    operators = SpectralOperators(run_config())
    field = np.zeros(operators.velocity_shape, dtype=np.complex128)
    field[0, 0, 1, 0] = 1.0
    field[0, 0, -1, 0] = 1.0
    field[1, 0, 1, 0] = 1.0e-14
    field[1, 0, -1, 0] = 1.0e-14

    numerator, denominator = operators.registered_divergence_norms(field)
    diagonal_denominator = float(np.linalg.norm(operators.wave_numbers * field))

    assert numerator == pytest.approx(np.sqrt(2.0) * 1.0e-14, rel=1.0e-15)
    assert denominator == pytest.approx(np.sqrt(2.0), rel=1.0e-15)
    assert numerator / denominator == pytest.approx(1.0e-14, rel=1.0e-15)
    assert numerator / diagonal_denominator == pytest.approx(1.0, rel=1.0e-15)


def test_inviscid_nonlinearity_is_energy_skew() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = operators.project(operators.forward(seeded_physical_field(operators)))
    nonlinear_hat = operators.nonlinear_hat(velocity_hat)

    energy_transfer = abs(operators.energy_inner_product(velocity_hat, nonlinear_hat))
    scale = operators.volume * np.linalg.norm(velocity_hat) * np.linalg.norm(nonlinear_hat)

    assert energy_transfer / scale < RELATIVE_TOLERANCE


def test_nonlinear_jvp_satisfies_exact_polarization_and_epsilon_controls() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = independently_seeded_velocity_hat(operators, 101)
    direction_hat = independently_seeded_velocity_hat(operators, 211)
    tangent_hat = operators.linearized_nonlinear_hat(velocity_hat, direction_hat)
    polarization = operators.nonlinear_hat(velocity_hat + direction_hat) - operators.nonlinear_hat(
        velocity_hat - direction_hat
    )

    assert relative_field_error(polarization, 2.0 * tangent_hat) <= JVP_PRIMARY_TOLERANCE
    errors = tuple(
        relative_field_error(
            (
                operators.nonlinear_hat(velocity_hat + epsilon * direction_hat)
                - operators.nonlinear_hat(velocity_hat - epsilon * direction_hat)
            )
            / (2.0 * epsilon),
            tangent_hat,
        )
        for epsilon in JVP_EPSILONS
    )
    assert errors[JVP_EPSILONS.index(1.0e-4)] <= JVP_PRIMARY_TOLERANCE
    assert max(errors) <= JVP_SWEEP_TOLERANCE


@pytest.mark.parametrize(
    "mutant",
    (one_cross_term_mutant, other_cross_term_mutant),
    ids=("missing-second-cross", "missing-first-cross"),
)
def test_nonlinear_jvp_controls_reject_each_missing_cross_term_mutation(
    mutant: LinearizedTangentMutation,
) -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = independently_seeded_velocity_hat(operators, 307)
    direction_hat = independently_seeded_velocity_hat(operators, 401)
    polarization = operators.nonlinear_hat(velocity_hat + direction_hat) - operators.nonlinear_hat(
        velocity_hat - direction_hat
    )
    mutated = mutant(operators, velocity_hat, direction_hat)

    assert relative_field_error(polarization, 2.0 * mutated) > 1.0e-3


def test_adjoint_linearized_nonlinearity_satisfies_real_pairing_identity() -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 907)
    direction_hat = independently_seeded_velocity_hat(operators, 1009)
    covector_hat = independently_seeded_velocity_hat(operators, 1103)
    tangent_hat = operators.linearized_nonlinear_hat(state_hat, direction_hat)
    adjoint_hat = operators.adjoint_linearized_nonlinear_hat(state_hat, covector_hat)
    left_pairing = operators.energy_inner_product(tangent_hat, covector_hat)
    right_pairing = operators.energy_inner_product(direction_hat, adjoint_hat)
    left_scale = energy_norm(operators, tangent_hat) * energy_norm(operators, covector_hat)
    right_scale = energy_norm(operators, direction_hat) * energy_norm(operators, adjoint_hat)

    assert (
        pairing_relative_error(left_pairing, right_pairing, left_scale, right_scale)
        <= ADJOINT_PAIRING_TOLERANCE
    )
    assert (
        min(abs(left_pairing), abs(right_pairing))
        / pairing_scale(
            left_pairing,
            right_pairing,
            left_scale,
            right_scale,
        )
        > ADJOINT_NONDEGENERACY_FLOOR
    )


def test_scalar_difference_denominator_rejects_cauchy_scaled_false_pass() -> None:
    finite_difference = 0.99998
    reference = 1.0
    cauchy_action_scale = 100.0
    old_cauchy_scaled_error = abs(finite_difference - reference) / max(
        abs(finite_difference),
        abs(reference),
        cauchy_action_scale,
        MINIMUM_NORM_DENOMINATOR,
    )

    assert old_cauchy_scaled_error <= ADJOINT_SCALAR_DIFFERENCE_TOLERANCE
    assert scalar_difference_relative_error(finite_difference, reference) == pytest.approx(2.0e-5)
    assert (
        scalar_difference_relative_error(finite_difference, reference)
        > ADJOINT_SCALAR_DIFFERENCE_TOLERANCE
    )


def test_adjoint_matches_forward_only_quadratic_scalar_difference() -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 1201)
    direction_hat = independently_seeded_velocity_hat(operators, 1301)
    covector_hat = independently_seeded_velocity_hat(operators, 1409)
    adjoint_hat = operators.adjoint_linearized_nonlinear_hat(state_hat, covector_hat)
    adjoint_pairing = operators.energy_inner_product(direction_hat, adjoint_hat)
    right_scale = energy_norm(operators, direction_hat) * energy_norm(operators, adjoint_hat)
    scalar_differences: dict[FiniteDifferenceEpsilon, EnergyInnerProduct] = {}
    left_scales: dict[FiniteDifferenceEpsilon, SpectralEnergyNorm] = {}
    scalar_errors: dict[FiniteDifferenceEpsilon, DerivativeRelativeError] = {}

    for epsilon in JVP_EPSILONS:
        plus_nonlinear = operators.nonlinear_hat(state_hat + epsilon * direction_hat)
        minus_nonlinear = operators.nonlinear_hat(state_hat - epsilon * direction_hat)
        plus_scalar = operators.energy_inner_product(covector_hat, plus_nonlinear)
        minus_scalar = operators.energy_inner_product(covector_hat, minus_nonlinear)
        scalar_difference = (plus_scalar - minus_scalar) / (2.0 * epsilon)
        centered_difference = (plus_nonlinear - minus_nonlinear) / (2.0 * epsilon)
        scalar_differences[epsilon] = scalar_difference
        left_scales[epsilon] = energy_norm(operators, centered_difference) * energy_norm(
            operators,
            covector_hat,
        )
        scalar_errors[epsilon] = scalar_difference_relative_error(
            scalar_difference,
            adjoint_pairing,
        )

    primary_scalar_difference = scalar_differences[ADJOINT_PRIMARY_EPSILON]
    primary_left_scale = left_scales[ADJOINT_PRIMARY_EPSILON]

    assert scalar_errors[ADJOINT_PRIMARY_EPSILON] <= ADJOINT_SCALAR_DIFFERENCE_TOLERANCE
    assert any(
        scalar_errors[epsilon] <= ADJOINT_ADJACENT_SCALAR_DIFFERENCE_TOLERANCE
        for epsilon in ADJOINT_ADJACENT_EPSILONS
    )
    assert (
        min(abs(primary_scalar_difference), abs(adjoint_pairing))
        / pairing_scale(
            primary_scalar_difference,
            adjoint_pairing,
            primary_left_scale,
            right_scale,
        )
        > ADJOINT_NONDEGENERACY_FLOOR
    )


def test_adjoint_and_jvp_project_contaminated_base_direction_and_covector() -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 1511)
    direction_hat = independently_seeded_velocity_hat(operators, 1601)
    covector_hat = independently_seeded_velocity_hat(operators, 1709)
    contamination_hat = adjoint_projection_contamination(operators)
    raw_state = np.asarray(state_hat + contamination_hat, dtype=np.complex128)
    raw_direction = np.asarray(direction_hat + contamination_hat, dtype=np.complex128)
    raw_covector = np.asarray(covector_hat + contamination_hat, dtype=np.complex128)
    expected_tangent = operators.linearized_nonlinear_hat(
        operators.project(raw_state),
        operators.project(raw_direction),
    )
    expected_adjoint = operators.adjoint_linearized_nonlinear_hat(
        operators.project(raw_state),
        operators.project(raw_covector),
    )

    actual_tangent = operators.linearized_nonlinear_hat(raw_state, raw_direction)
    actual_adjoint = operators.adjoint_linearized_nonlinear_hat(raw_state, raw_covector)

    assert relative_field_error(actual_tangent, expected_tangent) <= ADJOINT_PAIRING_TOLERANCE
    assert relative_field_error(actual_adjoint, expected_adjoint) <= ADJOINT_PAIRING_TOLERANCE


@pytest.mark.parametrize(
    "mutant",
    (
        reversed_first_cross_adjoint_mutant,
        reversed_second_cross_adjoint_mutant,
        wrong_curl_transpose_sign_mutant,
    ),
    ids=("reversed-omega-cross-z", "reversed-z-cross-u", "wrong-curl-sign"),
)
def test_adjoint_pairing_rejects_sign_and_cross_mutations(
    mutant: AdjointNonlinearMutation,
) -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 1801)
    direction_hat = independently_seeded_velocity_hat(operators, 1901)
    covector_hat = independently_seeded_velocity_hat(operators, 2003)
    tangent_hat = operators.linearized_nonlinear_hat(state_hat, direction_hat)
    left_pairing = operators.energy_inner_product(tangent_hat, covector_hat)
    mutated_adjoint = mutant(operators, state_hat, covector_hat)
    mutated_pairing = operators.energy_inner_product(direction_hat, mutated_adjoint)
    left_scale = energy_norm(operators, tangent_hat) * energy_norm(operators, covector_hat)
    right_scale = energy_norm(operators, direction_hat) * energy_norm(
        operators,
        mutated_adjoint,
    )

    assert (
        pairing_relative_error(left_pairing, mutated_pairing, left_scale, right_scale)
        > ADJOINT_MUTATION_FLOOR
    )


@pytest.mark.parametrize(
    ("contaminate_inputs", "mutant"),
    (
        (contaminate_adjoint_state, unprojected_state_adjoint_mutant),
        (contaminate_adjoint_covector, unprojected_covector_adjoint_mutant),
    ),
    ids=("unprojected-base", "unprojected-covector"),
)
def test_adjoint_projects_each_input_before_physical_multiplication(
    contaminate_inputs: AdjointInputContaminator,
    mutant: AdjointNonlinearMutation,
) -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 2111)
    covector_hat = independently_seeded_velocity_hat(operators, 2203)
    contamination_hat = adjoint_projection_contamination(operators)
    raw_state, raw_covector = contaminate_inputs(
        state_hat,
        covector_hat,
        contamination_hat,
    )
    expected = operators.adjoint_linearized_nonlinear_hat(
        operators.project(raw_state),
        operators.project(raw_covector),
    )

    actual = operators.adjoint_linearized_nonlinear_hat(raw_state, raw_covector)
    mutated = mutant(operators, raw_state, raw_covector)

    assert relative_field_error(actual, expected) <= ADJOINT_PAIRING_TOLERANCE
    assert relative_field_error(mutated, expected) > ADJOINT_MUTATION_FLOOR


def test_adjoint_projects_output_and_rejects_unprojected_output_mutation() -> None:
    operators = SpectralOperators(run_config())
    state_hat = independently_seeded_velocity_hat(operators, 2309)
    covector_hat = independently_seeded_velocity_hat(operators, 2411)
    actual = operators.adjoint_linearized_nonlinear_hat(state_hat, covector_hat)
    mutated = unprojected_output_adjoint_mutant(operators, state_hat, covector_hat)
    numerator, denominator = operators.registered_divergence_norms(actual)

    assert numerator <= RELATIVE_TOLERANCE * denominator
    assert np.count_nonzero(actual[:, 0, 0, 0]) == 0
    assert np.count_nonzero(actual[:, np.logical_not(operators.dealias_mask)]) == 0
    assert actual.dtype == np.dtype("<c16")
    assert actual.flags.c_contiguous
    operators.inverse_real(actual)
    assert relative_field_error(mutated, actual) > ADJOINT_MUTATION_FLOOR


@pytest.mark.parametrize(
    ("contaminate_inputs", "mutant"),
    (
        (contaminate_velocity_input, unprojected_velocity_mutant),
        (contaminate_direction_input, unprojected_direction_mutant),
    ),
    ids=("contaminated-base", "contaminated-direction"),
)
def test_nonlinear_jvp_projects_each_input_before_physical_multiplication(
    contaminate_inputs: TangentInputContaminator,
    mutant: LinearizedTangentMutation,
) -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = independently_seeded_velocity_hat(operators, 701)
    direction_hat = independently_seeded_velocity_hat(operators, 809)
    contamination_hat = strict_cutoff_contamination(operators)
    contaminated_velocity, contaminated_direction = contaminate_inputs(
        velocity_hat,
        direction_hat,
        contamination_hat,
    )
    expected = operators.linearized_nonlinear_hat(
        operators.project(contaminated_velocity),
        operators.project(contaminated_direction),
    )
    actual = operators.linearized_nonlinear_hat(
        contaminated_velocity,
        contaminated_direction,
    )
    mutated = mutant(operators, contaminated_velocity, contaminated_direction)

    assert relative_field_error(actual, expected) <= JVP_PRIMARY_TOLERANCE
    assert relative_field_error(mutated, expected) > INPUT_PROJECTION_MUTATION_FLOOR
    for output in (actual, mutated):
        numerator, denominator = operators.registered_divergence_norms(output)
        assert numerator <= RELATIVE_TOLERANCE * denominator
        assert np.count_nonzero(output[:, np.logical_not(operators.dealias_mask)]) == 0


def test_full_rhs_jvp_has_viscous_sign_projection_and_mask_sentinels() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = independently_seeded_velocity_hat(operators, 503)
    direction_hat = independently_seeded_velocity_hat(operators, 601)
    cutoff = operators.grid_size // 3
    direction_hat[1, cutoff, 0, 0] = 1.0j
    direction_hat[1, -cutoff, 0, 0] = -1.0j
    tangent_hat = operators.linearized_rhs_hat(velocity_hat, direction_hat)
    projected_direction = operators.project(direction_hat)
    epsilon = 1.0e-5
    centered = (
        operators.rhs_hat(velocity_hat + epsilon * projected_direction)
        - operators.rhs_hat(velocity_hat - epsilon * projected_direction)
    ) / (2.0 * epsilon)
    wrong_viscous_sign = (
        operators.linearized_nonlinear_hat(
            velocity_hat,
            projected_direction,
        )
        + operators.config.viscosity * operators.wave_number_squared * projected_direction
    )
    numerator, denominator = operators.registered_divergence_norms(tangent_hat)

    assert relative_field_error(centered, tangent_hat) <= JVP_SWEEP_TOLERANCE
    assert relative_field_error(centered, wrong_viscous_sign) > 1.0e-3
    assert numerator <= RELATIVE_TOLERANCE * denominator
    assert np.count_nonzero(tangent_hat[:, cutoff, :, :]) == 0
    assert np.count_nonzero(tangent_hat[:, -cutoff, :, :]) == 0


def test_inverse_real_accepts_large_exactly_hermitian_field() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = exactly_hermitian_hat(operators)
    expected = HIGH_AMPLITUDE * operators.inverse_real(velocity_hat)

    actual = operators.inverse_real(HIGH_AMPLITUDE * velocity_hat)

    round_trip_error = float(np.max(np.abs(actual - expected)))
    round_trip_scale = float(np.max(np.abs(expected)))
    assert round_trip_error <= (
        operators.config.absolute_tolerance + operators.config.relative_tolerance * round_trip_scale
    )


def test_inverse_real_rejects_large_relative_hermitian_violation() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = HIGH_AMPLITUDE * exactly_hermitian_hat(operators)
    real_scale = float(np.max(np.abs(operators.inverse_real(velocity_hat / HIGH_AMPLITUDE))))
    contamination = (
        RELATIVE_VIOLATION_FACTOR
        * operators.config.relative_tolerance
        * HIGH_AMPLITUDE
        * real_scale
    )
    contaminated_hat = velocity_hat.copy()
    contaminated_hat[0, 0, 0, 0] += 1j * contamination

    with pytest.raises(ValueError, match="not Hermitian"):
        operators.inverse_real(contaminated_hat)


def test_seed_1000_high_energy_candidate_reaches_diagnostics() -> None:
    run = SpectralRunConfig(
        grid_size=SWEEP_GRID_SIZE,
        viscosity=0.01,
        side_length=2.0 * np.pi,
        seed=SWEEP_SEED,
        active_bandwidth=2,
        absolute_tolerance=SWEEP_TOLERANCE,
        relative_tolerance=SWEEP_TOLERANCE,
    )
    search = ViabilitySearchConfig(
        run=run,
        energy_cap=SWEEP_ENERGY_CAP,
        candidate_count=64,
    )
    operators = SpectralOperators(run)
    candidate = generate_candidate_velocity_hat(search, 0)

    diagnostics = compute_critical_efficiency_diagnostics(operators, candidate)

    assert diagnostics.kinetic_energy > 0.0
