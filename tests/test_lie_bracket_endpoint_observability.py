from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import cast

import test_finite_support_clean_edge_obstruction as exact
import test_fourier_commutator_absorption_obstruction as fourier
import test_moving_shape_gradient_evolution as algebraic

type ExactField = fourier.ExactField
type RecursiveScalar = Fraction | RecursiveDual
type RecursiveGaussian = tuple[RecursiveScalar, RecursiveScalar]
type RecursiveVector = tuple[RecursiveGaussian, RecursiveGaussian, RecursiveGaussian]
type RecursiveField = dict[exact.Mode, RecursiveVector]
type RecursiveVectorField = Callable[[RecursiveField], RecursiveField]
type ExactMatrix = tuple[tuple[Fraction, ...], ...]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "lie-bracket-endpoint-observability.md"
)


class RecursiveDual:
    __slots__ = ("derivative", "value")

    value: RecursiveScalar
    derivative: RecursiveScalar

    def __init__(self, value: RecursiveScalar, derivative: RecursiveScalar) -> None:
        self.value = value
        self.derivative = derivative

    @staticmethod
    def _coerce(value: RecursiveScalar) -> RecursiveDual:
        if isinstance(value, RecursiveDual):
            return value
        return RecursiveDual(value, Fraction(0))

    def __add__(self, other: RecursiveScalar) -> RecursiveDual:
        right = self._coerce(other)
        return RecursiveDual(
            self.value + right.value,
            self.derivative + right.derivative,
        )

    def __radd__(self, other: RecursiveScalar) -> RecursiveDual:
        return self + other

    def __neg__(self) -> RecursiveDual:
        return RecursiveDual(-self.value, -self.derivative)

    def __sub__(self, other: RecursiveScalar) -> RecursiveDual:
        return self + (-self._coerce(other))

    def __rsub__(self, other: RecursiveScalar) -> RecursiveDual:
        return self._coerce(other) - self

    def __mul__(self, other: RecursiveScalar) -> RecursiveDual:
        right = self._coerce(other)
        return RecursiveDual(
            self.value * right.value,
            self.derivative * right.value + self.value * right.derivative,
        )

    def __rmul__(self, other: RecursiveScalar) -> RecursiveDual:
        return self * other

    def _reciprocal(self) -> RecursiveDual:
        return RecursiveDual(
            Fraction(1) / self.value,
            -self.derivative / (self.value * self.value),
        )

    def __truediv__(self, other: RecursiveScalar) -> RecursiveDual:
        return self * self._coerce(other)._reciprocal()

    def __rtruediv__(self, other: RecursiveScalar) -> RecursiveDual:
        return self._coerce(other) / self

    def __eq__(self, other: object) -> bool:
        if isinstance(other, RecursiveDual):
            return self.value == other.value and self.derivative == other.derivative
        return self.value == other and self.derivative == 0


def _recursive_add(*fields: RecursiveField) -> RecursiveField:
    exact_fields = cast(tuple[ExactField, ...], fields)
    return cast(RecursiveField, fourier._add(*exact_fields))


def _recursive_scale(field: RecursiveField, coefficient: RecursiveScalar) -> RecursiveField:
    return cast(
        RecursiveField,
        fourier._scale(cast(ExactField, field), cast(Fraction, coefficient)),
    )


def _recursive_inner(left: RecursiveField, right: RecursiveField) -> RecursiveScalar:
    return cast(
        RecursiveScalar,
        fourier._inner(cast(ExactField, left), cast(ExactField, right)),
    )


def _recursive_lambda(field: RecursiveField) -> RecursiveField:
    return cast(RecursiveField, fourier._lambda(cast(ExactField, field)))


def _recursive_nonlinear(field: RecursiveField) -> RecursiveField:
    return cast(RecursiveField, exact._nonlinear(cast(ExactField, field)))


def _recursive_y(shape: RecursiveField) -> RecursiveField:
    nonlinear = _recursive_nonlinear(shape)
    stretching = _recursive_inner(shape, nonlinear)
    return _recursive_add(
        _recursive_scale(nonlinear, Fraction(1) / (Fraction(2) * stretching)),
        _recursive_scale(shape, Fraction(-1, 2)),
    )


def _recursive_z(shape: RecursiveField) -> RecursiveField:
    nonlinear = _recursive_nonlinear(shape)
    lambda_shape = _recursive_lambda(shape)
    stretching = _recursive_inner(shape, nonlinear)
    dissipation = _recursive_inner(shape, lambda_shape)
    return _recursive_add(
        _recursive_scale(nonlinear, Fraction(1) / stretching),
        _recursive_scale(lambda_shape, Fraction(-1) / dissipation),
    )


def _zero_like(value: RecursiveScalar) -> RecursiveScalar:
    return value * Fraction(0)


def _coefficient(
    field: RecursiveField,
    mode: exact.Mode,
    template: RecursiveScalar,
) -> RecursiveVector:
    zero = _zero_like(template)
    zero_gaussian: RecursiveGaussian = zero, zero
    return field.get(mode, (zero_gaussian, zero_gaussian, zero_gaussian))


def _lift_field(base: RecursiveField, direction: RecursiveField) -> RecursiveField:
    template: RecursiveScalar = Fraction(0)
    for field in (base, direction):
        if field:
            template = next(iter(field.values()))[0][0]
            break

    lifted: RecursiveField = {}
    for mode in set(base) | set(direction):
        base_value = _coefficient(base, mode, template)
        direction_value = _coefficient(direction, mode, template)
        lifted[mode] = cast(
            RecursiveVector,
            tuple(
                tuple(
                    RecursiveDual(base_scalar, direction_scalar)
                    for base_scalar, direction_scalar in zip(
                        base_component,
                        direction_component,
                        strict=True,
                    )
                )
                for base_component, direction_component in zip(
                    base_value,
                    direction_value,
                    strict=True,
                )
            ),
        )
    return lifted


def _extract_derivative(field: RecursiveField) -> RecursiveField:
    derivative: RecursiveField = {}
    for mode, vector in field.items():
        extracted = cast(
            RecursiveVector,
            tuple(
                tuple(
                    scalar.derivative if isinstance(scalar, RecursiveDual) else _zero_like(scalar)
                    for scalar in component
                )
                for component in vector
            ),
        )
        if extracted != exact.ZERO_VECTOR:
            derivative[mode] = extracted
    return derivative


def _directional_derivative(
    vector_field: RecursiveVectorField,
    shape: RecursiveField,
    direction: RecursiveField,
) -> RecursiveField:
    return _extract_derivative(vector_field(_lift_field(shape, direction)))


def _lie_bracket(
    left: RecursiveVectorField,
    right: RecursiveVectorField,
) -> RecursiveVectorField:
    def bracket(shape: RecursiveField) -> RecursiveField:
        return _recursive_add(
            _directional_derivative(right, shape, left(shape)),
            _recursive_scale(
                _directional_derivative(left, shape, right(shape)),
                Fraction(-1),
            ),
        )

    return bracket


def _determinant(matrix: ExactMatrix) -> Fraction:
    if not matrix:
        return Fraction(1)
    return sum(
        (
            (-1) ** column
            * matrix[0][column]
            * _determinant(tuple(row[:column] + row[column + 1 :] for row in matrix[1:]))
            for column in range(len(matrix))
        ),
        start=Fraction(0),
    )


def _gram(directions: tuple[ExactField, ...]) -> ExactMatrix:
    return tuple(tuple(fourier._inner(left, right) for right in directions) for left in directions)


def _product(values: tuple[Fraction, ...]) -> Fraction:
    result = Fraction(1)
    for value in values:
        result *= value
    return result


def _as_recursive(field: ExactField) -> RecursiveField:
    return cast(RecursiveField, field)


def _as_exact(field: RecursiveField) -> ExactField:
    return cast(ExactField, field)


def _frame(
    shape: ExactField,
) -> tuple[ExactField, ExactField, ExactField, ExactField, Fraction, Fraction]:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = fourier._lambda(shape)
    stretching = fourier._inner(shape, nonlinear)
    dissipation = fourier._inner(shape, lambda_shape)
    direction_y = fourier._add(
        fourier._scale(nonlinear, 1 / (2 * stretching)),
        fourier._scale(shape, Fraction(-1, 2)),
    )
    direction_z = fourier._add(
        fourier._scale(nonlinear, 1 / stretching),
        fourier._scale(lambda_shape, -1 / dissipation),
    )
    return nonlinear, lambda_shape, direction_y, direction_z, stretching, dissipation


def _frame_derivatives(
    shape: ExactField,
    direction: ExactField,
) -> tuple[ExactField, ExactField]:
    nonlinear, lambda_shape, _, _, stretching, dissipation = _frame(shape)
    nonlinear_derivative = exact._linearized_nonlinear(shape, direction)
    stretching_derivative = fourier._stretching_derivative(shape, direction)
    dissipation_derivative = 2 * fourier._inner(direction, lambda_shape)
    derivative_y = fourier._tangent_projection(
        shape,
        fourier._add(
            fourier._scale(nonlinear_derivative, 1 / (2 * stretching)),
            fourier._scale(nonlinear, -stretching_derivative / (2 * stretching**2)),
            fourier._scale(direction, Fraction(-1, 2)),
        ),
    )
    derivative_z = fourier._tangent_projection(
        shape,
        fourier._add(
            fourier._scale(nonlinear_derivative, 1 / stretching),
            fourier._scale(nonlinear, -stretching_derivative / stretching**2),
            fourier._scale(fourier._lambda(direction), -1 / dissipation),
            fourier._scale(lambda_shape, dissipation_derivative / dissipation**2),
        ),
    )
    return derivative_y, derivative_z


def _bracket(shape: ExactField) -> ExactField:
    _, _, direction_y, direction_z, _, _ = _frame(shape)
    derivative_y_along_z, _ = _frame_derivatives(shape, direction_z)
    _, derivative_z_along_y = _frame_derivatives(shape, direction_y)
    return fourier._add(
        derivative_z_along_y,
        fourier._scale(derivative_y_along_z, Fraction(-1)),
    )


def _project_away(
    field: ExactField,
    directions: tuple[ExactField, ...],
) -> tuple[ExactField, Fraction]:
    orthogonal: list[ExactField] = []
    for direction in directions:
        candidate = direction
        for basis in orthogonal:
            candidate = fourier._add(
                candidate,
                fourier._scale(
                    basis,
                    -fourier._inner(basis, candidate) / fourier._inner(basis, basis),
                ),
            )
        if fourier._inner(candidate, candidate) != 0:
            orthogonal.append(candidate)

    residual = field
    for basis in orthogonal:
        residual = fourier._add(
            residual,
            fourier._scale(
                basis,
                -fourier._inner(basis, residual) / fourier._inner(basis, basis),
            ),
        )
    return residual, fourier._inner(residual, residual)


def _translation_directions(shape: ExactField) -> tuple[ExactField, ExactField, ExactField]:
    directions: list[ExactField] = []
    for axis in range(3):
        direction: ExactField = {}
        for mode, coefficient in shape.items():
            derivative = exact._vector_scale(
                coefficient,
                (Fraction(0), Fraction(mode[axis])),
            )
            if derivative != exact.ZERO_VECTOR:
                direction[mode] = derivative
        directions.append(direction)
    return directions[0], directions[1], directions[2]


def _horizontal_projection(
    field: ExactField,
    translations: tuple[ExactField, ExactField, ExactField],
) -> ExactField:
    horizontal, _ = _project_away(field, translations)
    return horizontal


def _orthogonal_frame(
    directions: tuple[ExactField, ...],
) -> tuple[tuple[ExactField, ...], tuple[Fraction, ...]]:
    orthogonal: list[ExactField] = []
    pivots: list[Fraction] = []
    for direction in directions:
        candidate = direction
        for basis in orthogonal:
            candidate = fourier._add(
                candidate,
                fourier._scale(
                    basis,
                    -fourier._inner(basis, candidate) / fourier._inner(basis, basis),
                ),
            )
        pivot = fourier._inner(candidate, candidate)
        pivots.append(pivot)
        if pivot != 0:
            orthogonal.append(candidate)
    return tuple(orthogonal), tuple(pivots)


def _scalar_observation_derivative(
    shape: ExactField,
    stretching_gradient: ExactField,
    base_direction: ExactField,
    observed_direction: ExactField,
    observed_direction_derivative: ExactField,
) -> Fraction:
    gradient_derivative = fourier._tangent_projection(
        shape,
        fourier._tangent_gradient_derivative(
            shape,
            stretching_gradient,
            base_direction,
        ),
    )
    _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
    return fourier._inner(gradient_derivative, observed_direction) + fourier._inner(
        tangent_gradient,
        observed_direction_derivative,
    )


def test_first_normal_bracket_is_the_exact_euler_laplacian_commutator() -> None:
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        nonlinear, lambda_shape, direction_y, direction_z, stretching, dissipation = _frame(shape)
        bracket = _bracket(shape)
        raw_commutator = fourier._add(
            exact._linearized_nonlinear(shape, lambda_shape),
            fourier._scale(fourier._lambda(nonlinear), Fraction(-1)),
        )
        projected_formula = fourier._scale(
            fourier._tangent_projection(shape, raw_commutator),
            1 / (2 * stretching * dissipation),
        )
        difference = fourier._add(
            bracket,
            fourier._scale(projected_formula, Fraction(-1)),
        )
        translations = _translation_directions(shape)
        horizontal_y = _horizontal_projection(direction_y, translations)
        horizontal_z = _horizontal_projection(direction_z, translations)
        horizontal_difference = _horizontal_projection(difference, translations)
        normal_difference, normal_difference_squared = _project_away(
            horizontal_difference,
            (horizontal_y, horizontal_z),
        )

        assert normal_difference == {}
        assert normal_difference_squared == 0


def test_cartan_antisymmetry_recovers_the_exact_first_bracket_observation() -> None:
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        stretching_gradient, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        _, _, direction_y, direction_z, _, _ = _frame(shape)
        derivative_y_along_y, derivative_z_along_y = _frame_derivatives(shape, direction_y)
        derivative_y_along_z, derivative_z_along_z = _frame_derivatives(shape, direction_z)
        del derivative_y_along_y, derivative_z_along_z
        y_of_c = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            direction_y,
            direction_z,
            derivative_z_along_y,
        )
        z_of_b = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            direction_z,
            direction_y,
            derivative_y_along_z,
        )

        horizontal_bracket = _horizontal_projection(
            _bracket(shape),
            _translation_directions(shape),
        )
        assert y_of_c - z_of_b == fourier._inner(tangent_gradient, horizontal_bracket)


def test_two_amplitudes_polarize_the_first_bracket_observation() -> None:
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        stretching_gradient, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        _, _, direction_y, direction_z, _, _ = _frame(shape)
        velocity_zero = fourier._scale(direction_z, Fraction(3, 2))
        velocity_one = fourier._add(direction_y, velocity_zero)
        derivative_y_zero, derivative_z_zero = _frame_derivatives(shape, velocity_zero)
        derivative_y_one, derivative_z_one = _frame_derivatives(shape, velocity_one)

        b_rate_zero = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            velocity_zero,
            direction_y,
            derivative_y_zero,
        )
        b_rate_one = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            velocity_one,
            direction_y,
            derivative_y_one,
        )
        c_rate_zero = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            velocity_zero,
            direction_z,
            derivative_z_zero,
        )
        c_rate_one = _scalar_observation_derivative(
            shape,
            stretching_gradient,
            velocity_one,
            direction_z,
            derivative_z_one,
        )

        reconstructed_y_b = b_rate_one - b_rate_zero
        reconstructed_z_b = Fraction(2, 3) * b_rate_zero
        reconstructed_y_c = c_rate_one - c_rate_zero
        reconstructed_z_c = Fraction(2, 3) * c_rate_zero
        derivative_y_along_y, derivative_z_along_y = _frame_derivatives(shape, direction_y)
        derivative_y_along_z, derivative_z_along_z = _frame_derivatives(shape, direction_z)
        direct_directional_derivatives = (
            _scalar_observation_derivative(
                shape,
                stretching_gradient,
                direction_y,
                direction_y,
                derivative_y_along_y,
            ),
            _scalar_observation_derivative(
                shape,
                stretching_gradient,
                direction_z,
                direction_y,
                derivative_y_along_z,
            ),
            _scalar_observation_derivative(
                shape,
                stretching_gradient,
                direction_y,
                direction_z,
                derivative_z_along_y,
            ),
            _scalar_observation_derivative(
                shape,
                stretching_gradient,
                direction_z,
                direction_z,
                derivative_z_along_z,
            ),
        )

        assert (
            reconstructed_y_b,
            reconstructed_z_b,
            reconstructed_y_c,
            reconstructed_z_c,
        ) == direct_directional_derivatives

        horizontal_bracket = _horizontal_projection(
            _bracket(shape),
            _translation_directions(shape),
        )
        assert reconstructed_y_c - reconstructed_z_b == fourier._inner(
            tangent_gradient,
            horizontal_bracket,
        )


def test_first_bracket_detects_but_does_not_close_both_fourier_residuals() -> None:
    expected = (
        (
            Fraction(23, 648),
            Fraction(698_112, 8303),
            Fraction(983_127, 2020),
            Fraction(75_907_611, 145_844),
            Fraction(-1_312_065, 7676),
            Fraction(672_485_526, 1_561_885),
        ),
        (
            Fraction(387, 31_250),
            Fraction(22_026_225, 83_248),
            Fraction(750_826_777_685, 71_364_969),
            Fraction(36_685_406_515_625, 8_635_161_249),
            Fraction(-2_651_195_077_625, 785_014_659),
            Fraction(165_584_839_365_644, 21_130_794_153),
        ),
    )
    for shape, values in zip(
        (fourier._build_adverse_shape(), fourier._build_positive_shape()),
        expected,
        strict=True,
    ):
        _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        _, _, direction_y, direction_z, _, _ = _frame(shape)
        bracket = _bracket(shape)
        translations = _translation_directions(shape)
        horizontal_frame = tuple(
            _horizontal_projection(field, translations)
            for field in (direction_y, direction_z, bracket)
        )
        orthogonal_frame, pivots = _orthogonal_frame(horizontal_frame)
        _, initial_residual_squared = _project_away(
            tangent_gradient,
            horizontal_frame[:2],
        )
        _, bracket_residual_squared = _project_away(
            tangent_gradient,
            horizontal_frame,
        )

        assert (
            _determinant(_gram(translations)),
            _determinant(_gram(horizontal_frame[:2])),
            initial_residual_squared,
            pivots[2],
            fourier._inner(tangent_gradient, orthogonal_frame[2]),
            bracket_residual_squared,
        ) == values
        assert all(
            fourier._inner(tangent_gradient, translation) == 0 for translation in translations
        )
        assert bracket_residual_squared > 0


def test_integer_dilation_transports_the_first_bracket_and_its_observation() -> None:
    dilation = 3
    for shape in (fourier._build_adverse_shape(), fourier._build_positive_shape()):
        _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        bracket = _bracket(shape)
        horizontal_bracket = _horizontal_projection(bracket, _translation_directions(shape))
        dilated_shape = fourier._dilate(shape, dilation)
        _, _, dilated_gradient, _ = fourier._gradient_and_commutator(dilated_shape)
        dilated_bracket = _bracket(dilated_shape)
        dilated_horizontal_bracket = _horizontal_projection(
            dilated_bracket,
            _translation_directions(dilated_shape),
        )

        assert dilated_bracket == fourier._dilate(bracket, dilation)
        assert dilated_horizontal_bracket == fourier._dilate(horizontal_bracket, dilation)
        assert dilated_gradient == fourier._dilate(tangent_gradient, dilation)
        assert fourier._inner(dilated_gradient, dilated_horizontal_bracket) == fourier._inner(
            tangent_gradient,
            horizontal_bracket,
        )


def test_recursive_dual_lie_flags_through_depth_three_remain_incomplete() -> None:
    first_bracket = _lie_bracket(_recursive_y, _recursive_z)
    y_first_bracket = _lie_bracket(_recursive_y, first_bracket)
    z_first_bracket = _lie_bracket(_recursive_z, first_bracket)
    y_y_first_bracket = _lie_bracket(_recursive_y, y_first_bracket)
    z_y_first_bracket = _lie_bracket(_recursive_z, y_first_bracket)
    y_z_first_bracket = _lie_bracket(_recursive_y, z_first_bracket)
    z_z_first_bracket = _lie_bracket(_recursive_z, z_first_bracket)

    expected = (
        (
            (26, 70, 70, 136, 136, 136),
            Fraction(23, 648),
            Fraction(698_112, 8303),
            (
                Fraction(165_919, 92),
                Fraction(2_792_448, 59_896_759),
                Fraction(75_907_611, 145_844),
                Fraction(7_189_358_472_850_176, 112_768_097),
                Fraction(5_699_901_580_194_240, 6_886_673_931_851),
                Fraction(388_972_120_196_140_755_298_992, 108_896_026_523),
                Fraction(
                    10_726_015_495_386_338_332_010_975_526_912,
                    53_653_782_955_766_883_617_123,
                ),
                Fraction(0),
            ),
            (
                Fraction(983_127, 2020),
                Fraction(672_485_526, 1_561_885),
                Fraction(405_522_520_098, 1_508_255_215),
                Fraction(
                    1_692_078_098_939_498_388_009,
                    6_336_758_608_753_133_545,
                ),
            ),
            Fraction(-1_312_065, 7676),
            (2, 3, 5, 7),
        ),
        (
            (26, 78, 78, 142, 142, 142),
            Fraction(387, 31_250),
            Fraction(22_026_225, 83_248),
            (
                Fraction(812_457, 172),
                Fraction(7_342_075, 131_076_396),
                Fraction(36_685_406_515_625, 8_635_161_249),
                Fraction(
                    39_016_810_613_534_852_734_375,
                    207_102_913_493_553,
                ),
                Fraction(
                    29_730_734_722_189_834_033_203_125,
                    13_161_487_661_401_277_465_487,
                ),
                Fraction(
                    56_175_036_998_007_355_395_992_974_658_776_077_452_433_593_750,
                    3_887_056_466_186_529_355_892_672_965_237_773,
                ),
                Fraction(
                    211_648_842_940_129_815_741_451_591_083_314_796_152_356_476_157_226_562_500,
                    221_708_551_340_103_795_697_005_567_617_032_959_777_299_839_779,
                ),
                Fraction(
                    170_114_153_952_809_851_354_916_070_445_611_762_889_302_211_987_431_640_625_000,
                    55_979_561_233_016_717_666_704_735_323_788_711_848_864_324_162_922_560_173,
                ),
            ),
            (
                Fraction(750_826_777_685, 71_364_969),
                Fraction(165_584_839_365_644, 21_130_794_153),
                Fraction(
                    204_474_487_556_728_770_493_492,
                    27_399_845_119_970_151_045,
                ),
                Fraction(
                    113_372_716_564_268_942_864_464_400_584_482_706_268_594_417_501_861_856,
                    17_419_689_364_767_728_778_743_405_613_630_644_519_864_546_507_513,
                ),
            ),
            Fraction(-2_651_195_077_625, 785_014_659),
            (2, 3, 5, 8),
        ),
    )

    for shape, values in zip(
        (fourier._build_adverse_shape(), fourier._build_positive_shape()),
        expected,
        strict=True,
    ):
        recursive_shape = _as_recursive(shape)
        direction_y = _recursive_y(recursive_shape)
        direction_z = _recursive_z(recursive_shape)
        bracket_y_z = first_bracket(recursive_shape)
        bracket_y_yz = y_first_bracket(recursive_shape)
        bracket_z_yz = z_first_bracket(recursive_shape)
        bracket_y_y_yz = y_y_first_bracket(recursive_shape)
        bracket_z_y_yz = z_y_first_bracket(recursive_shape)
        bracket_y_z_yz = y_z_first_bracket(recursive_shape)
        bracket_z_z_yz = z_z_first_bracket(recursive_shape)

        assert (
            _recursive_add(
                bracket_z_y_yz,
                _recursive_scale(bracket_y_z_yz, Fraction(-1)),
            )
            == {}
        )
        assert _as_exact(bracket_y_z) == _bracket(shape)

        unprojected_flag = tuple(
            _as_exact(field)
            for field in (
                direction_y,
                direction_z,
                bracket_y_z,
                bracket_y_yz,
                bracket_z_yz,
                bracket_y_y_yz,
                bracket_z_y_yz,
                bracket_z_z_yz,
            )
        )
        translations = _translation_directions(shape)
        horizontal_flag = tuple(
            _horizontal_projection(field, translations) for field in unprojected_flag
        )
        _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        _, pivots = _orthogonal_frame(horizontal_flag)
        residuals = tuple(
            _project_away(tangent_gradient, horizontal_flag[:stop])[1] for stop in (2, 3, 5, 8)
        )
        ranks = tuple(sum(pivot != 0 for pivot in pivots[:stop]) for stop in (2, 3, 5, 8))
        support_sizes = tuple(
            len(field)
            for field in (
                bracket_y_z,
                bracket_y_yz,
                bracket_z_yz,
                bracket_y_y_yz,
                bracket_z_y_yz,
                bracket_z_z_yz,
            )
        )
        (
            expected_support_sizes,
            expected_translation_determinant,
            expected_endpoint_determinant,
            expected_pivots,
            expected_residuals,
            expected_first_bracket_pairing,
            expected_ranks,
        ) = values

        assert support_sizes == expected_support_sizes
        assert _determinant(_gram(translations)) == expected_translation_determinant > 0
        assert _determinant(_gram(horizontal_flag[:2])) == expected_endpoint_determinant > 0
        assert pivots == expected_pivots
        assert residuals == expected_residuals
        assert all(residual > 0 for residual in residuals)
        assert ranks == expected_ranks
        assert all(
            fourier._inner(horizontal, translation) == 0
            for horizontal in horizontal_flag
            for translation in translations
        )
        assert all(
            fourier._inner(tangent_gradient, translation) == 0 for translation in translations
        )
        orthogonal_flag, _ = _orthogonal_frame(horizontal_flag)
        assert fourier._inner(tangent_gradient, orthogonal_flag[2]) == (
            expected_first_bracket_pairing
        )
        for stop, rank in zip((2, 3, 5, 8), expected_ranks, strict=True):
            determinant = _determinant(_gram(horizontal_flag[:stop]))
            if rank == stop:
                assert determinant == _product(pivots[:stop]) > 0
            else:
                assert determinant == 0


def test_algebraic_first_bracket_can_remain_inside_the_observed_plane() -> None:
    direction_y = algebraic.direction_y()
    direction_z = algebraic.direction_z()
    bracket = algebraic.add(
        algebraic.frame_derivative_z(direction_y),
        algebraic.scale(Fraction(-1), algebraic.frame_derivative_y(direction_z)),
    )
    tangent_gradient = algebraic.gradient_h()
    residual = (Fraction(0), Fraction(0), Fraction(0), algebraic.FIXED_RESIDUAL)

    assert bracket == (
        Fraction(0),
        Fraction(-15, 2),
        Fraction(-7, 2),
        Fraction(0),
    )
    assert algebraic.dot(tangent_gradient, bracket) == Fraction(23, 4)
    assert algebraic.dot(residual, bracket) == 0


def test_proof_records_the_statewise_theorem_and_exact_scope() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "Y(C)-Z(B)=dH([Y,Z])",
        "R_v=P_v-T_v Gamma_v^(-1)T_v^*",
        "(partial_jv)_hat(k)=i k_j v_hat(k)",
        "Q_v[Y,Z]",
        "DN_v[Lambda v]-Lambda N(v)",
        "||P_F h||^2=b^T G^dagger b",
        "C_tau^(1)-C_tau^(0)-(2/3)B_tau^(0)",
        "recursive exact dual number",
        "det Gamma_-=23/648>0",
        "det Gamma_+=387/31250>0",
        "672485526/1561885>0",
        "165584839365644/21130794153>0",
        "405522520098/1508255215",
        "204474487556728770493492/27399845119970151045",
        "rank is exactly seven",
        "maximum bracket depth",
        "No bracket of depth four is claimed here",
        "single target trajectory",
        "not a trajectory observability theorem",
        "not a solution of three-dimensional Navier--Stokes regularity",
    ):
        assert required in proof
