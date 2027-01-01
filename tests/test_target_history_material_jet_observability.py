from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import test_finite_support_clean_edge_obstruction as exact
import test_fourier_commutator_absorption_obstruction as fourier
import test_lie_bracket_endpoint_observability as lie
from pydantic import BaseModel, ConfigDict

type ExactField = fourier.ExactField
type ExactMatrix = tuple[tuple[Fraction, ...], ...]
type ExactVector3 = tuple[Fraction, Fraction, Fraction]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "target-history-material-jet-observability.md"
)


class TargetJetPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    endpoint_b: Fraction
    endpoint_c: Fraction
    y_rate: Fraction
    translation_determinant: Fraction
    velocity: ExactField
    acceleration: ExactField
    dual_acceleration: ExactField
    horizontal_velocity: ExactField
    horizontal_acceleration: ExactField
    moving_horizontal_acceleration: ExactField
    moving_projection_discrepancy_squared: Fraction
    velocity_support: int
    acceleration_support: int
    outside_directional_support: int
    gram_determinant: Fraction
    residual_squared: Fraction
    history_determinant_leading_coefficient: Fraction


def _recursive_target_velocity(
    shape: lie.RecursiveField,
    amplitude_coordinate: lie.RecursiveScalar,
) -> lie.RecursiveField:
    return lie._recursive_add(
        lie._recursive_scale(lie._recursive_y(shape), amplitude_coordinate),
        lie._recursive_scale(lie._recursive_z(shape), Fraction(3, 2)),
    )


def _joint_dual_acceleration(
    shape: ExactField,
    velocity: ExactField,
    y_rate: Fraction,
) -> ExactField:
    lifted_shape = lie._lift_field(lie._as_recursive(shape), lie._as_recursive(velocity))
    lifted_y = lie.RecursiveDual(Fraction(0), y_rate)
    ambient_derivative = lie._as_exact(
        lie._extract_derivative(_recursive_target_velocity(lifted_shape, lifted_y))
    )
    return fourier._tangent_projection(shape, ambient_derivative)


def _directional_domain(shape: ExactField, direction: ExactField) -> set[exact.Mode]:
    shape_support = set(shape)
    direction_support = set(direction)
    return (
        shape_support
        | direction_support
        | {
            exact._add_modes(shape_mode, direction_mode)
            for shape_mode in shape_support
            for direction_mode in direction_support
        }
    )


def _solve_exact(matrix: ExactMatrix, right: ExactVector3) -> ExactVector3:
    determinant = lie._determinant(matrix)
    assert determinant != 0
    numerators = tuple(
        lie._determinant(
            tuple(
                tuple(
                    right[row] if column == replaced else entry for column, entry in enumerate(line)
                )
                for row, line in enumerate(matrix)
            )
        )
        for replaced in range(3)
    )
    return numerators[0] / determinant, numerators[1] / determinant, numerators[2] / determinant


def _matrix_vector(matrix: ExactMatrix, vector: ExactVector3) -> ExactVector3:
    values = tuple(
        sum((entry * vector[column] for column, entry in enumerate(row)), start=Fraction(0))
        for row in matrix
    )
    return values[0], values[1], values[2]


def _direct_moving_projector_acceleration(
    shape: ExactField,
    velocity: ExactField,
    sphere_acceleration: ExactField,
) -> ExactField:
    translations = lie._translation_directions(shape)
    translation_rates = lie._translation_directions(velocity)
    gamma = lie._gram(translations)
    action = tuple(fourier._inner(translation, velocity) for translation in translations)
    assert len(action) == 3
    coefficients = _solve_exact(gamma, (action[0], action[1], action[2]))
    horizontal_velocity = fourier._add(
        velocity,
        *(
            fourier._scale(translation, -coefficient)
            for translation, coefficient in zip(
                translations,
                coefficients,
                strict=True,
            )
        ),
    )
    assert horizontal_velocity == lie._horizontal_projection(velocity, translations)

    gamma_rate = tuple(
        tuple(
            fourier._inner(translation_rates[row], translations[column])
            + fourier._inner(translations[row], translation_rates[column])
            for column in range(3)
        )
        for row in range(3)
    )
    action_rate = tuple(
        fourier._inner(translation_rates[index], velocity)
        + fourier._inner(translations[index], sphere_acceleration)
        for index in range(3)
    )
    gamma_rate_times_coefficients = _matrix_vector(gamma_rate, coefficients)
    coefficient_rates = _solve_exact(
        gamma,
        (
            action_rate[0] - gamma_rate_times_coefficients[0],
            action_rate[1] - gamma_rate_times_coefficients[1],
            action_rate[2] - gamma_rate_times_coefficients[2],
        ),
    )
    assert _matrix_vector(gamma, coefficient_rates) == (
        action_rate[0] - gamma_rate_times_coefficients[0],
        action_rate[1] - gamma_rate_times_coefficients[1],
        action_rate[2] - gamma_rate_times_coefficients[2],
    )

    ambient_rate = fourier._add(
        sphere_acceleration,
        *(
            fourier._scale(translation, -rate)
            for translation, rate in zip(
                translations,
                coefficient_rates,
                strict=True,
            )
        ),
        *(
            fourier._scale(rate, -coefficient)
            for rate, coefficient in zip(
                translation_rates,
                coefficients,
                strict=True,
            )
        ),
    )
    sphere_rate = fourier._tangent_projection(shape, ambient_rate)
    return lie._horizontal_projection(sphere_rate, translations)


def _target_packet(shape: ExactField) -> TargetJetPacket:
    _, _, direction_y, direction_z, _, _ = lie._frame(shape)
    _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
    endpoint_b = fourier._inner(tangent_gradient, direction_y)
    endpoint_c = fourier._inner(tangent_gradient, direction_z)
    y_rate = Fraction(9, 2) * endpoint_c

    velocity = fourier._scale(direction_z, Fraction(3, 2))
    _, derivative_z_along_velocity = lie._frame_derivatives(shape, velocity)
    direct_acceleration = fourier._add(
        fourier._scale(direction_y, y_rate),
        fourier._scale(derivative_z_along_velocity, Fraction(3, 2)),
    )

    _, derivative_z_along_z = lie._frame_derivatives(shape, direction_z)
    formula_acceleration = fourier._add(
        fourier._scale(direction_y, Fraction(9, 2) * endpoint_c),
        fourier._scale(derivative_z_along_z, Fraction(9, 4)),
    )
    dual_acceleration = _joint_dual_acceleration(shape, velocity, y_rate)
    assert direct_acceleration == formula_acceleration == dual_acceleration

    translations = lie._translation_directions(shape)
    horizontal_velocity = lie._horizontal_projection(velocity, translations)
    horizontal_acceleration = lie._horizontal_projection(direct_acceleration, translations)
    _, derivative_z_along_horizontal_velocity = lie._frame_derivatives(
        shape,
        horizontal_velocity,
    )
    moving_horizontal_acceleration = lie._horizontal_projection(
        fourier._add(
            fourier._scale(direction_y, y_rate),
            fourier._scale(derivative_z_along_horizontal_velocity, Fraction(3, 2)),
        ),
        translations,
    )
    moving_projection_discrepancy = fourier._add(
        moving_horizontal_acceleration,
        fourier._scale(horizontal_acceleration, Fraction(-1)),
    )
    gram_determinant = lie._determinant(lie._gram((horizontal_velocity, horizontal_acceleration)))
    residual_squared = lie._project_away(
        tangent_gradient,
        (horizontal_velocity, horizontal_acceleration),
    )[1]
    directional_domain = _directional_domain(shape, velocity)

    return TargetJetPacket(
        endpoint_b=endpoint_b,
        endpoint_c=endpoint_c,
        y_rate=y_rate,
        translation_determinant=lie._determinant(lie._gram(translations)),
        velocity=velocity,
        acceleration=direct_acceleration,
        dual_acceleration=dual_acceleration,
        horizontal_velocity=horizontal_velocity,
        horizontal_acceleration=horizontal_acceleration,
        moving_horizontal_acceleration=moving_horizontal_acceleration,
        moving_projection_discrepancy_squared=fourier._inner(
            moving_projection_discrepancy,
            moving_projection_discrepancy,
        ),
        velocity_support=len(velocity),
        acceleration_support=len(direct_acceleration),
        outside_directional_support=len(set(direct_acceleration) - directional_domain),
        gram_determinant=gram_determinant,
        residual_squared=residual_squared,
        history_determinant_leading_coefficient=gram_determinant / 12,
    )


def test_actual_threshold_target_has_two_independent_horizontal_material_jets() -> None:
    expected = (
        (
            Fraction(68_273, 38),
            Fraction(1_296_936, 361),
            Fraction(5_836_212, 361),
            Fraction(23, 648),
            26,
            76,
            Fraction(89_842_110_124_528_155_852, 2_997_383),
            Fraction(11_446_083_519_540_271, 23_479_691_726_135),
            Fraction(7_486_842_510_377_346_321, 2_997_383),
        ),
        (
            Fraction(28_766, 33),
            Fraction(1_900_295, 1089),
            Fraction(1_900_295, 242),
            Fraction(387, 31_250),
            26,
            80,
            Fraction(27_374_362_437_934_976_160_330_625, 78_005_373_952),
            Fraction(
                4_139_474_415_342_434_244_092_311_085,
                394_190_819_106_263_656_708_761,
            ),
            Fraction(
                27_374_362_437_934_976_160_330_625,
                936_064_487_424,
            ),
        ),
    )

    for shape, values in zip(
        (fourier._build_adverse_shape(), fourier._build_positive_shape()),
        expected,
        strict=True,
    ):
        packet = _target_packet(shape)
        assert (
            packet.endpoint_b,
            packet.endpoint_c,
            packet.y_rate,
            packet.translation_determinant,
            packet.velocity_support,
            packet.acceleration_support,
            packet.gram_determinant,
            packet.residual_squared,
            packet.history_determinant_leading_coefficient,
        ) == values
        assert packet.y_rate > 0
        assert packet.gram_determinant > 0
        assert packet.residual_squared > 0
        assert packet.history_determinant_leading_coefficient > 0
        assert packet.moving_projection_discrepancy_squared > 0
        assert packet.outside_directional_support == 0


def test_material_jets_are_complete_admissible_and_translation_horizontal() -> None:
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        packet = _target_packet(shape)
        translations = lie._translation_directions(shape)
        assert packet.acceleration == packet.dual_acceleration
        assert any(
            fourier._inner(packet.velocity, translation) != 0 for translation in translations
        )
        assert fourier._inner(shape, packet.velocity) == 0
        assert fourier._inner(shape, packet.acceleration) == 0
        assert all(
            fourier._inner(field, translation) == 0
            for field in (packet.horizontal_velocity, packet.horizontal_acceleration)
            for translation in translations
        )
        for field in (packet.velocity, packet.acceleration):
            assert exact.ZERO_MODE not in field
            assert all(
                exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
                for mode, coefficient in field.items()
            )
            assert all(
                field[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
                for mode, coefficient in field.items()
            )


def test_moving_translation_projector_derivative_is_exact_equation_eight() -> None:
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        packet = _target_packet(shape)
        direct_projector_derivative = _direct_moving_projector_acceleration(
            shape,
            packet.velocity,
            packet.acceleration,
        )
        assert direct_projector_derivative == packet.moving_horizontal_acceleration
        assert direct_projector_derivative != packet.horizontal_acceleration


def test_critical_dilation_transports_both_target_material_jets() -> None:
    dilation = 3
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        packet = _target_packet(shape)
        dilated_packet = _target_packet(fourier._dilate(shape, dilation))
        assert dilated_packet.endpoint_b == packet.endpoint_b
        assert dilated_packet.endpoint_c == packet.endpoint_c
        assert dilated_packet.y_rate == packet.y_rate
        assert dilated_packet.velocity == fourier._dilate(packet.velocity, dilation)
        assert dilated_packet.acceleration == fourier._dilate(packet.acceleration, dilation)
        assert dilated_packet.horizontal_velocity == fourier._dilate(
            packet.horizontal_velocity,
            dilation,
        )
        assert dilated_packet.horizontal_acceleration == fourier._dilate(
            packet.horizontal_acceleration,
            dilation,
        )
        assert dilated_packet.moving_horizontal_acceleration == fourier._dilate(
            packet.moving_horizontal_acceleration,
            dilation,
        )
        assert dilated_packet.velocity_support == packet.velocity_support
        assert dilated_packet.acceleration_support == packet.acceleration_support
        assert dilated_packet.gram_determinant == packet.gram_determinant
        assert dilated_packet.residual_squared == packet.residual_squared
        assert (
            dilated_packet.moving_projection_discrepancy_squared
            == packet.moving_projection_discrepancy_squared
        )
        assert (
            dilated_packet.history_determinant_leading_coefficient
            == packet.history_determinant_leading_coefficient
        )


def test_proof_states_the_conditional_history_theorem_and_exact_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "V_1=R_v V=R_v(3Z/2)",
        "V_2=R_v{(9/2) C Y+(9/4) nabla_Z Z}",
        "R_v nabla_tau(R_vV)=R_v DV[(R_vV,y_tau)]",
        "must not be relabeled as the covariant acceleration of the moving horizontal lift",
        "T^4/12",
        "one actual target trajectory",
        "not amplitude polarization",
        "No cutoff-uniform",
        "does not prove trajectory closure",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
