from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

ExactRational = Annotated[
    Fraction,
    Field(description="Exact rational quantity used by the proof replay"),
]
SobolevOrder = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Order of a homogeneous Sobolev norm"),
]
CertifiedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether an exact certificate invariant was verified"),
]
FourierWaveNumber = Annotated[
    int,
    Strict(),
    Field(description="Integer component of an exact certificate Fourier mode"),
]
CertificationFourierMode = tuple[FourierWaveNumber, FourierWaveNumber, FourierWaveNumber]
CertificationFourierModes = tuple[CertificationFourierMode, ...]
RationalBounds = tuple[ExactRational, ExactRational]
ExactComplexInterval = tuple[RationalBounds, RationalBounds]
ExactVectorInterval = tuple[
    ExactComplexInterval,
    ExactComplexInterval,
    ExactComplexInterval,
]
ExactFourierField = dict[CertificationFourierMode, ExactVectorInterval]
ReciprocalInteger = Annotated[int, Strict(), Field(gt=1)]
SeriesTermCount = Annotated[int, Strict(), Field(ge=1)]
LatticePower = Literal[4, 6]
LatticeCutoff = Annotated[int, Strict(), Field(ge=1)]
ProofStatement = Annotated[str, Field(min_length=1)]

VISCOSITY = Fraction(1, 100)
TARGET_TIME = Fraction(1, 1_000_000)
CONTROL_THEOREM_TIME = Fraction(1, 900_000)
CONTROL_SLOPE = Fraction(6)
H3_RADIUS = Fraction(10)
K3 = Fraction(323, 1_000)
G3 = Fraction(219, 500)
MODAL_RATIO_LOWER = Fraction(3_903, 10_000)
MODAL_RATIO_UPPER = Fraction(3_904, 10_000)
PI_COARSE_LOWER = Fraction(333, 106)
PI_COARSE_UPPER = Fraction(355, 113)
LATTICE_CUTOFF = 4
EMBEDDING_H2_LIMIT = Fraction(335, 1_000)
INITIAL_MODES: CertificationFourierModes = (
    (1, 0, 0),
    (-1, 0, 0),
    (0, 1, 0),
    (0, -1, 0),
    (-1, -1, 0),
    (1, 1, 0),
)


class CertificateVerificationError(ArithmeticError):
    pass


class _CertificateModel(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class RationalInterval(_CertificateModel):
    lower: ExactRational
    upper: ExactRational

    @model_validator(mode="after")
    def endpoints_are_ordered(self) -> Self:
        if self.lower >= self.upper:
            raise ValueError("rational interval lower endpoint must be smaller")
        return self


class SobolevNormCertificate(_CertificateModel):
    order: SobolevOrder
    squared_lower: ExactRational
    squared_upper: ExactRational
    strict_upper: ExactRational
    strict_squared_margin: ExactRational


class QLipschitzCertificate(_CertificateModel):
    vorticity_time_derivative_upper: ExactRational
    vorticity_time_derivative_lipschitz_upper: ExactRational
    enstrophy_upper: ExactRational
    enstrophy_lipschitz_upper: ExactRational
    enstrophy_production_upper: ExactRational
    enstrophy_production_lipschitz_upper: ExactRational
    second_enstrophy_derivative_upper: ExactRational
    second_enstrophy_derivative_lipschitz_upper: ExactRational
    q_lipschitz_upper: ExactRational
    q_lipschitz_limit: ExactRational
    q_lipschitz_margin: ExactRational


class LocalPersistenceCertificate(_CertificateModel):
    pi: RationalInterval
    modal_ratio: RationalInterval
    initial_modes: CertificationFourierModes
    initial_support_is_2d3c: CertifiedFlag
    embedding_h2_squared_upper: ExactRational
    embedding_h3_squared_upper: ExactRational
    u1: SobolevNormCertificate
    u3: SobolevNormCertificate
    u4: SobolevNormCertificate
    u5: SobolevNormCertificate
    residual_h3_squared_upper: ExactRational
    epsilon3_upper: ExactRational
    epsilon3_margin: ExactRational
    linear_coefficient_upper: ExactRational
    linear_coefficient_margin: ExactRational
    target_time: ExactRational
    control_theorem_time: ExactRational
    control_supersolution_margin: ExactRational
    h3_control_upper: ExactRational
    h3_control_margin: ExactRational
    h3_radius_margin: ExactRational
    q_initial_lower: ExactRational
    q_initial_margin: ExactRational
    q_lipschitz: QLipschitzCertificate
    q_drift_upper: ExactRational
    q_time_lower: ExactRational
    q_time_margin: ExactRational
    enstrophy_time_lower: ExactRational
    initial_efficiency_lower: ExactRational


def _require_strict(
    lesser: ExactRational,
    greater: ExactRational,
    statement: ProofStatement,
) -> None:
    if lesser >= greater:
        raise CertificateVerificationError(statement)


def _require_at_most(
    value: ExactRational,
    limit: ExactRational,
    statement: ProofStatement,
) -> None:
    if value > limit:
        raise CertificateVerificationError(statement)


def _point_interval(value: ExactRational) -> RationalBounds:
    return value, value


def _interval_add(left: RationalBounds, right: RationalBounds) -> RationalBounds:
    return left[0] + right[0], left[1] + right[1]


def _interval_negate(value: RationalBounds) -> RationalBounds:
    return -value[1], -value[0]


def _interval_subtract(left: RationalBounds, right: RationalBounds) -> RationalBounds:
    return _interval_add(left, _interval_negate(right))


def _interval_multiply(left: RationalBounds, right: RationalBounds) -> RationalBounds:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _interval_scale(value: RationalBounds, scalar: ExactRational) -> RationalBounds:
    return _interval_multiply(value, _point_interval(scalar))


def _interval_divide(
    numerator: RationalBounds,
    denominator: RationalBounds,
) -> RationalBounds:
    if denominator[0] <= 0:
        raise CertificateVerificationError("interval denominator must be positive")
    return _interval_multiply(
        numerator,
        (1 / denominator[1], 1 / denominator[0]),
    )


def _square_upper(value: RationalBounds) -> ExactRational:
    return max(abs(value[0]), abs(value[1])) ** 2


def _sqrt_bounds(value: RationalBounds) -> RationalBounds:
    if value[0] <= 0:
        raise CertificateVerificationError("square-root interval must be positive")

    lower_floor = Fraction(0)
    lower_ceiling = max(Fraction(1), value[0])
    upper_floor = Fraction(0)
    upper_ceiling = max(Fraction(1), value[1])
    for _ in range(96):
        lower_midpoint = (lower_floor + lower_ceiling) / 2
        if lower_midpoint**2 <= value[0]:
            lower_floor = lower_midpoint
        else:
            lower_ceiling = lower_midpoint

        upper_midpoint = (upper_floor + upper_ceiling) / 2
        if upper_midpoint**2 >= value[1]:
            upper_ceiling = upper_midpoint
        else:
            upper_floor = upper_midpoint
    return lower_floor, upper_ceiling


def _complex_add(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    return _interval_add(left[0], right[0]), _interval_add(left[1], right[1])


def _complex_subtract(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    return _interval_subtract(left[0], right[0]), _interval_subtract(left[1], right[1])


def _complex_multiply(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    real = _interval_subtract(
        _interval_multiply(left[0], right[0]),
        _interval_multiply(left[1], right[1]),
    )
    imaginary = _interval_add(
        _interval_multiply(left[0], right[1]),
        _interval_multiply(left[1], right[0]),
    )
    return real, imaginary


def _complex_scale(
    value: ExactComplexInterval,
    scalar: ExactRational,
) -> ExactComplexInterval:
    return _interval_scale(value[0], scalar), _interval_scale(value[1], scalar)


def _complex_times_i(value: ExactComplexInterval) -> ExactComplexInterval:
    return _interval_negate(value[1]), value[0]


def _complex_conjugate(value: ExactComplexInterval) -> ExactComplexInterval:
    return value[0], _interval_negate(value[1])


def _zero_complex() -> ExactComplexInterval:
    zero = _point_interval(Fraction(0))
    return zero, zero


def _zero_vector() -> ExactVectorInterval:
    zero = _zero_complex()
    return zero, zero, zero


def _vector_add(
    left: ExactVectorInterval,
    right: ExactVectorInterval,
) -> ExactVectorInterval:
    return (
        _complex_add(left[0], right[0]),
        _complex_add(left[1], right[1]),
        _complex_add(left[2], right[2]),
    )


def _vector_scale(
    value: ExactVectorInterval,
    scalar: ExactRational,
) -> ExactVectorInterval:
    return (
        _complex_scale(value[0], scalar),
        _complex_scale(value[1], scalar),
        _complex_scale(value[2], scalar),
    )


def _complex_vector_cross(
    left: ExactVectorInterval,
    right: ExactVectorInterval,
) -> ExactVectorInterval:
    return (
        _complex_subtract(
            _complex_multiply(left[1], right[2]),
            _complex_multiply(left[2], right[1]),
        ),
        _complex_subtract(
            _complex_multiply(left[2], right[0]),
            _complex_multiply(left[0], right[2]),
        ),
        _complex_subtract(
            _complex_multiply(left[0], right[1]),
            _complex_multiply(left[1], right[0]),
        ),
    )


def _curl_coefficient(
    mode: CertificationFourierMode,
    coefficient: ExactVectorInterval,
) -> ExactVectorInterval:
    zero = _point_interval(Fraction(0))
    wave: ExactVectorInterval = (
        (_point_interval(Fraction(mode[0])), zero),
        (_point_interval(Fraction(mode[1])), zero),
        (_point_interval(Fraction(mode[2])), zero),
    )
    cross = _complex_vector_cross(wave, coefficient)
    return (
        _complex_times_i(cross[0]),
        _complex_times_i(cross[1]),
        _complex_times_i(cross[2]),
    )


def _project_coefficient(
    mode: CertificationFourierMode,
    coefficient: ExactVectorInterval,
) -> ExactVectorInterval:
    squared_length = sum(component**2 for component in mode)
    if squared_length == 0:
        return _zero_vector()
    wave_dot_coefficient = _zero_complex()
    for component, value in zip(mode, coefficient, strict=True):
        wave_dot_coefficient = _complex_add(
            wave_dot_coefficient,
            _complex_scale(value, Fraction(component)),
        )
    return (
        _complex_subtract(
            coefficient[0],
            _complex_scale(wave_dot_coefficient, Fraction(mode[0], squared_length)),
        ),
        _complex_subtract(
            coefficient[1],
            _complex_scale(wave_dot_coefficient, Fraction(mode[1], squared_length)),
        ),
        _complex_subtract(
            coefficient[2],
            _complex_scale(wave_dot_coefficient, Fraction(mode[2], squared_length)),
        ),
    )


def _initial_velocity_intervals(modal_ratio: RationalInterval) -> ExactFourierField:
    zero = _point_interval(Fraction(0))
    modal_bounds = (modal_ratio.lower, modal_ratio.upper)
    one_plus_twice_modal = _interval_add(
        _point_interval(Fraction(1)),
        _interval_scale(modal_bounds, Fraction(2)),
    )
    modal_root = _sqrt_bounds(modal_bounds)
    square_root_two = _sqrt_bounds(_point_interval(Fraction(2)))
    first_scale = _interval_divide(
        _interval_scale(one_plus_twice_modal, 4 * VISCOSITY),
        modal_root,
    )
    third_imaginary_scale = _interval_scale(
        _interval_multiply(square_root_two, one_plus_twice_modal),
        2 * VISCOSITY,
    )
    third_vertical_scale = _interval_scale(
        one_plus_twice_modal,
        4 * VISCOSITY,
    )
    first_mode = (
        (zero, zero),
        (first_scale, zero),
        (zero, first_scale),
    )
    second_mode = (
        (first_scale, zero),
        (zero, zero),
        (zero, first_scale),
    )
    third_mode = (
        (zero, third_imaginary_scale),
        (zero, _interval_negate(third_imaginary_scale)),
        (third_vertical_scale, zero),
    )
    positive_modes: ExactFourierField = {
        (1, 0, 0): first_mode,
        (0, 1, 0): second_mode,
        (-1, -1, 0): third_mode,
    }
    field = dict(positive_modes)
    for mode, coefficient in positive_modes.items():
        negative_mode = (-mode[0], -mode[1], -mode[2])
        field[negative_mode] = (
            _complex_conjugate(coefficient[0]),
            _complex_conjugate(coefficient[1]),
            _complex_conjugate(coefficient[2]),
        )
    return field


def _initial_residual_h3_squared_upper(
    modal_ratio: RationalInterval,
    pi: RationalInterval,
) -> ExactRational:
    velocity = _initial_velocity_intervals(modal_ratio)
    vorticity = {
        mode: _curl_coefficient(mode, coefficient)
        for mode, coefficient in velocity.items()
    }
    nonlinear: ExactFourierField = {}
    for left_mode, left_coefficient in velocity.items():
        for right_mode, right_vorticity in vorticity.items():
            output_mode = (
                left_mode[0] + right_mode[0],
                left_mode[1] + right_mode[1],
                left_mode[2] + right_mode[2],
            )
            product = _complex_vector_cross(left_coefficient, right_vorticity)
            nonlinear[output_mode] = _vector_add(
                nonlinear.get(output_mode, _zero_vector()),
                product,
            )
    residual = {
        mode: _project_coefficient(mode, coefficient)
        for mode, coefficient in nonlinear.items()
        if mode != (0, 0, 0)
    }
    for mode, coefficient in velocity.items():
        squared_length = sum(component**2 for component in mode)
        residual[mode] = _vector_add(
            residual.get(mode, _zero_vector()),
            _vector_scale(coefficient, -VISCOSITY * squared_length),
        )

    coefficient_sum_upper = Fraction(0)
    for mode, coefficient in residual.items():
        squared_length = sum(component**2 for component in mode)
        mode_weight = squared_length**3
        for real, imaginary in coefficient:
            coefficient_sum_upper += mode_weight * (
                _square_upper(real) + _square_upper(imaginary)
            )
    volume_upper = (2 * pi.upper) ** 3
    return volume_upper * coefficient_sum_upper


def _arctangent_bounds(
    reciprocal: ReciprocalInteger,
    term_count: SeriesTermCount,
) -> RationalBounds:
    partial_sum = Fraction(0)
    for term_index in range(term_count):
        sign = 1 if term_index % 2 == 0 else -1
        denominator = (2 * term_index + 1) * reciprocal ** (2 * term_index + 1)
        partial_sum += Fraction(sign, denominator)
    next_sign = 1 if term_count % 2 == 0 else -1
    next_denominator = (2 * term_count + 1) * reciprocal ** (2 * term_count + 1)
    next_partial_sum = partial_sum + Fraction(next_sign, next_denominator)
    if next_partial_sum < partial_sum:
        return next_partial_sum, partial_sum
    return partial_sum, next_partial_sum


def _machin_pi_bounds() -> RationalInterval:
    arctangent_fifth = _arctangent_bounds(5, 6)
    arctangent_two_hundred_thirty_ninth = _arctangent_bounds(239, 3)
    lower = (
        16 * arctangent_fifth[0]
        - 4 * arctangent_two_hundred_thirty_ninth[1]
    )
    upper = (
        16 * arctangent_fifth[1]
        - 4 * arctangent_two_hundred_thirty_ninth[0]
    )
    _require_strict(PI_COARSE_LOWER, lower, "Machin lower bound must exceed 333/106")
    _require_strict(upper, PI_COARSE_UPPER, "Machin upper bound must be below 355/113")
    return RationalInterval(lower=lower, upper=upper)


def _lattice_sum_upper(power: LatticePower, cutoff: LatticeCutoff) -> ExactRational:
    lattice_sum = Fraction(0)
    for first in range(-cutoff, cutoff + 1):
        for second in range(-cutoff, cutoff + 1):
            for third in range(-cutoff, cutoff + 1):
                squared_length = first**2 + second**2 + third**2
                if squared_length > 0:
                    lattice_sum += Fraction(1, squared_length ** (power // 2))
    if power == 4:
        return lattice_sum + Fraction(24, cutoff) + Fraction(2, 3 * cutoff**3)
    if power == 6:
        return lattice_sum + Fraction(8, cutoff**3) + Fraction(2, 5 * cutoff**5)
    raise CertificateVerificationError("lattice proof supports only powers four and six")


def _sobolev_squared_bounds(
    order: SobolevOrder,
    pi: RationalInterval,
) -> RationalBounds:
    volume_lower = (2 * pi.lower) ** 3
    volume_upper = (2 * pi.upper) ** 3
    lower = (
        64
        * VISCOSITY**2
        * volume_lower
        * (1 + 2 * MODAL_RATIO_LOWER) ** 2
        * (2 + 2**order * MODAL_RATIO_LOWER)
        / MODAL_RATIO_UPPER
    )
    upper = (
        64
        * VISCOSITY**2
        * volume_upper
        * (1 + 2 * MODAL_RATIO_UPPER) ** 2
        * (2 + 2**order * MODAL_RATIO_UPPER)
        / MODAL_RATIO_LOWER
    )
    return lower, upper


def _sobolev_norm_certificate(
    order: SobolevOrder,
    strict_upper: ExactRational,
    pi: RationalInterval,
) -> SobolevNormCertificate:
    squared_lower, squared_upper = _sobolev_squared_bounds(order, pi)
    strict_squared_margin = strict_upper**2 - squared_upper
    _require_strict(
        squared_upper,
        strict_upper**2,
        f"homogeneous H{order} bound did not close",
    )
    return SobolevNormCertificate(
        order=order,
        squared_lower=squared_lower,
        squared_upper=squared_upper,
        strict_upper=strict_upper,
        strict_squared_margin=strict_squared_margin,
    )


def _q_lipschitz_certificate() -> QLipschitzCertificate:
    radius = H3_RADIUS
    embedding = EMBEDDING_H2_LIMIT
    vorticity_time_derivative = VISCOSITY * radius + 2 * embedding * radius**2
    vorticity_time_derivative_lipschitz = VISCOSITY + 4 * embedding * radius
    enstrophy = radius**2 / 2
    enstrophy_lipschitz = radius
    enstrophy_production = embedding * radius**3 + VISCOSITY * radius**2
    enstrophy_production_lipschitz = (
        3 * embedding * radius**2 + 2 * VISCOSITY * radius
    )
    second_enstrophy_derivative = vorticity_time_derivative * (
        3 * embedding * radius**2 + 2 * VISCOSITY * radius
    )
    second_enstrophy_derivative_lipschitz = (
        3 * embedding * vorticity_time_derivative_lipschitz * radius**2
        + 6 * embedding * radius * vorticity_time_derivative
        + 2 * VISCOSITY * vorticity_time_derivative
        + 2 * VISCOSITY * radius * vorticity_time_derivative_lipschitz
    )
    _require_at_most(
        vorticity_time_derivative,
        Fraction(671, 10),
        "H_M must not exceed 67.1",
    )
    _require_strict(
        vorticity_time_derivative_lipschitz,
        Fraction(14),
        "L_H must be below 14",
    )
    _require_strict(
        enstrophy_production_lipschitz,
        Fraction(101),
        "L_E' must be below 101",
    )
    _require_strict(
        second_enstrophy_derivative,
        Fraction(6_757),
        "B_E'' must be below 6757",
    )
    _require_strict(
        second_enstrophy_derivative_lipschitz,
        Fraction(2_701),
        "L_E'' must be below 2701",
    )
    q_lipschitz_upper = (
        enstrophy_lipschitz * second_enstrophy_derivative
        + enstrophy * second_enstrophy_derivative_lipschitz
        + 4 * enstrophy_production * enstrophy_production_lipschitz
    )
    q_lipschitz_limit = Fraction(338_000)
    _require_strict(
        q_lipschitz_upper,
        q_lipschitz_limit,
        "Q Lipschitz bound must be below 338000",
    )
    return QLipschitzCertificate(
        vorticity_time_derivative_upper=vorticity_time_derivative,
        vorticity_time_derivative_lipschitz_upper=(
            vorticity_time_derivative_lipschitz
        ),
        enstrophy_upper=enstrophy,
        enstrophy_lipschitz_upper=enstrophy_lipschitz,
        enstrophy_production_upper=enstrophy_production,
        enstrophy_production_lipschitz_upper=enstrophy_production_lipschitz,
        second_enstrophy_derivative_upper=second_enstrophy_derivative,
        second_enstrophy_derivative_lipschitz_upper=(
            second_enstrophy_derivative_lipschitz
        ),
        q_lipschitz_upper=q_lipschitz_upper,
        q_lipschitz_limit=q_lipschitz_limit,
        q_lipschitz_margin=q_lipschitz_limit - q_lipschitz_upper,
    )


def certify_local_persistence() -> LocalPersistenceCertificate:
    pi = _machin_pi_bounds()
    modal_ratio = RationalInterval(
        lower=MODAL_RATIO_LOWER,
        upper=MODAL_RATIO_UPPER,
    )
    _require_strict(
        (8 * modal_ratio.lower + 1) ** 2,
        Fraction(17),
        "modal-ratio lower endpoint must lie below sqrt(17)",
    )
    _require_strict(
        Fraction(17),
        (8 * modal_ratio.upper + 1) ** 2,
        "modal-ratio upper endpoint must lie above sqrt(17)",
    )

    volume_lower = (2 * pi.lower) ** 3
    embedding_h2_squared_upper = (
        _lattice_sum_upper(4, LATTICE_CUTOFF) / volume_lower
    )
    embedding_h3_squared_upper = (
        _lattice_sum_upper(6, LATTICE_CUTOFF) / volume_lower
    )
    _require_strict(
        embedding_h2_squared_upper,
        EMBEDDING_H2_LIMIT**2,
        "homogeneous H2 embedding constant must be below 0.335",
    )
    _require_strict(
        embedding_h3_squared_upper,
        Fraction(1),
        "homogeneous H3 embedding constant must be below one",
    )

    u1 = _sobolev_norm_certificate(1, Fraction(6), pi)
    u3 = _sobolev_norm_certificate(3, Fraction(9), pi)
    u4 = _sobolev_norm_certificate(4, Fraction(11), pi)
    u5 = _sobolev_norm_certificate(5, Fraction(14), pi)
    _require_strict(Fraction(25), u1.squared_lower, "initial H1 norm must exceed five")

    residual_h3_squared_upper = _initial_residual_h3_squared_upper(modal_ratio, pi)
    epsilon3_upper = Fraction(43, 10)
    residual_h3_squared_margin = epsilon3_upper**2 - residual_h3_squared_upper
    epsilon3_margin = residual_h3_squared_margin / (2 * epsilon3_upper)
    _require_strict(
        residual_h3_squared_upper,
        epsilon3_upper**2,
        "datum-specific H3 residual must be below 43/10",
    )
    linear_coefficient_upper = -VISCOSITY + G3 * 9 + K3 * 11
    linear_coefficient_margin = Fraction(8) - linear_coefficient_upper
    _require_strict(
        linear_coefficient_upper,
        Fraction(8),
        "control linear coefficient must be below eight",
    )

    extended_control = CONTROL_SLOPE * CONTROL_THEOREM_TIME
    control_rhs_upper = (
        epsilon3_upper
        + linear_coefficient_upper * extended_control
        + G3 * extended_control**2
    )
    control_supersolution_margin = CONTROL_SLOPE - control_rhs_upper
    _require_strict(
        control_rhs_upper,
        CONTROL_SLOPE,
        "Rbar=6t must be a strict control supersolution",
    )
    h3_control_upper = CONTROL_SLOPE * TARGET_TIME
    h3_control_limit = Fraction(3, 500_000)
    _require_at_most(
        h3_control_upper,
        h3_control_limit,
        "H3 control must not exceed 6e-6",
    )
    h3_control_margin = h3_control_limit - h3_control_upper
    h3_radius_margin = H3_RADIUS - (u3.strict_upper + h3_control_upper)
    _require_strict(
        u3.strict_upper + h3_control_upper,
        H3_RADIUS,
        "the controlled solution must stay inside the H3 radius ten ball",
    )

    q_initial_lower = (
        4_096
        * volume_lower**2
        * VISCOSITY**6
        * (2 * modal_ratio.lower + 1) ** 4
        * (339 * modal_ratio.lower + 217)
        / modal_ratio.upper**3
    )
    q_initial_margin = q_initial_lower - 14
    _require_strict(Fraction(14), q_initial_lower, "Q(0) must exceed fourteen")

    q_lipschitz = _q_lipschitz_certificate()
    q_drift_upper = q_lipschitz.q_lipschitz_upper * h3_control_upper
    q_time_lower = Fraction(14) - q_drift_upper
    q_time_margin = q_time_lower - 10
    _require_strict(Fraction(10), q_time_lower, "Q(t) must exceed ten")

    curl_norm_time_lower = Fraction(5) - h3_control_upper
    enstrophy_time_lower = curl_norm_time_lower**2 / 2
    _require_strict(Fraction(0), enstrophy_time_lower, "enstrophy must stay positive")
    initial_efficiency_lower = modal_ratio.lower / (
        32
        * (2 * pi.upper) ** 2
        * (1 + 2 * modal_ratio.upper)
        * (1 + modal_ratio.upper) ** 2
    )
    _require_strict(
        Fraction(0),
        initial_efficiency_lower,
        "initial critical efficiency must be positive",
    )

    initial_support_is_2d3c = all(mode[2] == 0 for mode in INITIAL_MODES)
    if not initial_support_is_2d3c:
        raise CertificateVerificationError("initial support must have zero vertical wave number")

    return LocalPersistenceCertificate(
        pi=pi,
        modal_ratio=modal_ratio,
        initial_modes=INITIAL_MODES,
        initial_support_is_2d3c=initial_support_is_2d3c,
        embedding_h2_squared_upper=embedding_h2_squared_upper,
        embedding_h3_squared_upper=embedding_h3_squared_upper,
        u1=u1,
        u3=u3,
        u4=u4,
        u5=u5,
        residual_h3_squared_upper=residual_h3_squared_upper,
        epsilon3_upper=epsilon3_upper,
        epsilon3_margin=epsilon3_margin,
        linear_coefficient_upper=linear_coefficient_upper,
        linear_coefficient_margin=linear_coefficient_margin,
        target_time=TARGET_TIME,
        control_theorem_time=CONTROL_THEOREM_TIME,
        control_supersolution_margin=control_supersolution_margin,
        h3_control_upper=h3_control_upper,
        h3_control_margin=h3_control_margin,
        h3_radius_margin=h3_radius_margin,
        q_initial_lower=q_initial_lower,
        q_initial_margin=q_initial_margin,
        q_lipschitz=q_lipschitz,
        q_drift_upper=q_drift_upper,
        q_time_lower=q_time_lower,
        q_time_margin=q_time_margin,
        enstrophy_time_lower=enstrophy_time_lower,
        initial_efficiency_lower=initial_efficiency_lower,
    )
