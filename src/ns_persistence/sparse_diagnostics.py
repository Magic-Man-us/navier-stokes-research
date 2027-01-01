from __future__ import annotations

from fractions import Fraction

from ns_persistence.certification.intervals import (
    add_intervals,
    complex_add,
    complex_scale,
    complex_subtract,
    complex_times_i,
    divide_intervals,
    multiply_intervals,
    point_interval,
    scale_interval,
    square_interval,
    subtract_intervals,
    vector_abs_squared,
    vector_add,
    vector_cross,
    vector_real_inner_product,
    vector_scale,
    zero_complex_interval,
    zero_vector_interval,
)
from ns_persistence.models import SparseDiagnosticIntervals, SparseFieldEvaluation
from ns_persistence.types import (
    ExactRational,
    ExactSparseFourierField,
    ExactVectorInterval,
    FourierMode,
    HomogeneousSobolevOrder,
    OrderedModePairCount,
    RationalIntervalBounds,
)


class SparseDiagnosticVerificationError(ArithmeticError):
    pass


def _mode_sum(left: FourierMode, right: FourierMode) -> FourierMode:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def _squared_mode_length(mode: FourierMode) -> int:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _field_add(
    left: ExactSparseFourierField,
    right: ExactSparseFourierField,
) -> ExactSparseFourierField:
    support = set(left) | set(right)
    return {
        mode: vector_add(
            left.get(mode, zero_vector_interval()),
            right.get(mode, zero_vector_interval()),
        )
        for mode in sorted(support)
    }


def _curl_coefficient(
    mode: FourierMode,
    coefficient: ExactVectorInterval,
) -> ExactVectorInterval:
    zero = zero_complex_interval()
    wave: ExactVectorInterval = (
        (point_interval(Fraction(mode[0])), zero[1]),
        (point_interval(Fraction(mode[1])), zero[1]),
        (point_interval(Fraction(mode[2])), zero[1]),
    )
    cross = vector_cross(wave, coefficient)
    return (
        complex_times_i(cross[0]),
        complex_times_i(cross[1]),
        complex_times_i(cross[2]),
    )


def _curl_field(field: ExactSparseFourierField) -> ExactSparseFourierField:
    return {mode: _curl_coefficient(mode, coefficient) for mode, coefficient in field.items()}


def _project_coefficient(
    mode: FourierMode,
    coefficient: ExactVectorInterval,
) -> ExactVectorInterval:
    squared_length = _squared_mode_length(mode)
    if squared_length == 0:
        return zero_vector_interval()
    wave_dot_coefficient = zero_complex_interval()
    for component, value in zip(mode, coefficient, strict=True):
        wave_dot_coefficient = complex_add(
            wave_dot_coefficient,
            complex_scale(value, point_interval(Fraction(component))),
        )
    return (
        complex_subtract(
            coefficient[0],
            complex_scale(
                wave_dot_coefficient,
                point_interval(Fraction(mode[0], squared_length)),
            ),
        ),
        complex_subtract(
            coefficient[1],
            complex_scale(
                wave_dot_coefficient,
                point_interval(Fraction(mode[1], squared_length)),
            ),
        ),
        complex_subtract(
            coefficient[2],
            complex_scale(
                wave_dot_coefficient,
                point_interval(Fraction(mode[2], squared_length)),
            ),
        ),
    )


def _project_field(field: ExactSparseFourierField) -> ExactSparseFourierField:
    return {mode: _project_coefficient(mode, coefficient) for mode, coefficient in field.items()}


def _laplacian_field(field: ExactSparseFourierField) -> ExactSparseFourierField:
    return {
        mode: vector_scale(
            coefficient,
            point_interval(Fraction(-_squared_mode_length(mode))),
        )
        for mode, coefficient in field.items()
    }


def _convolution_cross(
    left: ExactSparseFourierField,
    right: ExactSparseFourierField,
) -> tuple[ExactSparseFourierField, OrderedModePairCount]:
    convolution: ExactSparseFourierField = {}
    for left_mode, left_coefficient in left.items():
        for right_mode, right_coefficient in right.items():
            output_mode = _mode_sum(left_mode, right_mode)
            convolution[output_mode] = vector_add(
                convolution.get(output_mode, zero_vector_interval()),
                vector_cross(left_coefficient, right_coefficient),
            )
    return convolution, len(left) * len(right)


def _nonlinear_evaluation(
    velocity: ExactSparseFourierField,
    inverse_sqrt_volume: RationalIntervalBounds,
) -> SparseFieldEvaluation:
    vorticity = _curl_field(velocity)
    convolution, ordered_pair_count = _convolution_cross(velocity, vorticity)
    projected = _project_field(convolution)
    nonlinear = {
        mode: vector_scale(coefficient, inverse_sqrt_volume)
        for mode, coefficient in projected.items()
    }
    return SparseFieldEvaluation.from_field(nonlinear, ordered_pair_count)


def _linearized_rhs(
    velocity: ExactSparseFourierField,
    direction: ExactSparseFourierField,
    inverse_sqrt_volume: RationalIntervalBounds,
    viscosity: ExactRational,
) -> SparseFieldEvaluation:
    velocity_vorticity = _curl_field(velocity)
    direction_vorticity = _curl_field(direction)
    first_convolution, first_count = _convolution_cross(
        direction,
        velocity_vorticity,
    )
    second_convolution, second_count = _convolution_cross(
        velocity,
        direction_vorticity,
    )
    projected = _project_field(_field_add(first_convolution, second_convolution))
    nonlinear = {
        mode: vector_scale(coefficient, inverse_sqrt_volume)
        for mode, coefficient in projected.items()
    }
    viscous = {
        mode: vector_scale(coefficient, point_interval(viscosity))
        for mode, coefficient in _laplacian_field(direction).items()
    }
    field = _field_add(nonlinear, viscous)
    return SparseFieldEvaluation.from_field(field, first_count + second_count)


def homogeneous_sobolev_squared(
    field: ExactSparseFourierField,
    order: HomogeneousSobolevOrder,
) -> RationalIntervalBounds:
    result = point_interval(Fraction(0))
    for mode, coefficient in field.items():
        weight = Fraction(_squared_mode_length(mode) ** order)
        result = add_intervals(
            result,
            scale_interval(vector_abs_squared(coefficient), weight),
        )
    return result


def sparse_rhs(
    velocity: ExactSparseFourierField,
    inverse_sqrt_volume: RationalIntervalBounds,
    viscosity: ExactRational,
) -> SparseFieldEvaluation:
    nonlinear = _nonlinear_evaluation(velocity, inverse_sqrt_volume)
    viscous = {
        mode: vector_scale(coefficient, point_interval(viscosity))
        for mode, coefficient in _laplacian_field(velocity).items()
    }
    field = _field_add(nonlinear.field, viscous)
    return SparseFieldEvaluation.from_field(field, nonlinear.ordered_pair_count)


def verify_sparse_rhs(
    velocity: ExactSparseFourierField,
    residual: ExactSparseFourierField,
    inverse_sqrt_volume: RationalIntervalBounds,
    viscosity: ExactRational,
) -> None:
    expected = sparse_rhs(velocity, inverse_sqrt_volume, viscosity)
    if set(residual) != set(expected.field):
        raise SparseDiagnosticVerificationError(
            "sparse residual support omits or adds a generated mode"
        )
    for mode in expected.generated_support:
        if residual[mode] != expected.field[mode]:
            raise SparseDiagnosticVerificationError(
                f"sparse residual coefficient differs at mode {mode}"
            )


def _field_real_inner_product(
    left: ExactSparseFourierField,
    right: ExactSparseFourierField,
) -> RationalIntervalBounds:
    support = set(left) | set(right)
    result = point_interval(Fraction(0))
    for mode in support:
        result = add_intervals(
            result,
            vector_real_inner_product(
                left.get(mode, zero_vector_interval()),
                right.get(mode, zero_vector_interval()),
            ),
        )
    return result


def evaluate_sparse_diagnostics(
    velocity: ExactSparseFourierField,
    inverse_sqrt_volume: RationalIntervalBounds,
    side_length: RationalIntervalBounds,
    viscosity: ExactRational,
) -> SparseDiagnosticIntervals:
    residual = sparse_rhs(velocity, inverse_sqrt_volume, viscosity)
    linearized = _linearized_rhs(
        velocity,
        residual.field,
        inverse_sqrt_volume,
        viscosity,
    )
    vorticity = _curl_field(velocity)
    vorticity_residual = _curl_field(residual.field)
    vorticity_linearized = _curl_field(linearized.field)
    kinetic_energy = scale_interval(
        homogeneous_sobolev_squared(velocity, 0),
        Fraction(1, 2),
    )
    h1_squared = homogeneous_sobolev_squared(velocity, 1)
    enstrophy = scale_interval(h1_squared, Fraction(1, 2))
    enstrophy_production = _field_real_inner_product(
        vorticity,
        vorticity_residual,
    )
    second_enstrophy_derivative = add_intervals(
        homogeneous_sobolev_squared(residual.field, 1),
        _field_real_inner_product(vorticity, vorticity_linearized),
    )
    q = subtract_intervals(
        multiply_intervals(enstrophy, second_enstrophy_derivative),
        scale_interval(square_interval(enstrophy_production), Fraction(2)),
    )
    enstrophy_squared = square_interval(enstrophy)
    critical_efficiency = divide_intervals(
        multiply_intervals(
            scale_interval(side_length, viscosity),
            enstrophy_production,
        ),
        enstrophy_squared,
    )
    enstrophy_cubed = multiply_intervals(enstrophy_squared, enstrophy)
    critical_efficiency_derivative = divide_intervals(
        multiply_intervals(scale_interval(side_length, viscosity), q),
        enstrophy_cubed,
    )
    return SparseDiagnosticIntervals(
        initial_support=tuple(sorted(velocity)),
        residual_support=residual.generated_support,
        linearized_support=linearized.generated_support,
        residual_ordered_pair_count=residual.ordered_pair_count,
        linearized_ordered_pair_count=linearized.ordered_pair_count,
        kinetic_energy=kinetic_energy,
        h1_squared=h1_squared,
        h3_squared=homogeneous_sobolev_squared(velocity, 3),
        h4_squared=homogeneous_sobolev_squared(velocity, 4),
        h5_squared=homogeneous_sobolev_squared(velocity, 5),
        residual_h3_squared=homogeneous_sobolev_squared(residual.field, 3),
        enstrophy=enstrophy,
        enstrophy_production=enstrophy_production,
        second_enstrophy_derivative=second_enstrophy_derivative,
        q=q,
        critical_efficiency=critical_efficiency,
        critical_efficiency_derivative=critical_efficiency_derivative,
    )
