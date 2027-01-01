from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.intervals import (
    add_intervals,
    complex_conjugate,
    divide_intervals,
    multiply_intervals,
    negate_interval,
    point_interval,
    scale_interval,
    sqrt_interval,
    subtract_intervals,
    vector_abs_squared,
    zero_complex_interval,
)
from ns_persistence.lattice import (
    integer_lattice_rank,
    is_closed_triad,
    primitive_integer_normal,
)
from ns_persistence.models import SparseDiagnosticIntervals
from ns_persistence.sparse_diagnostics import evaluate_sparse_diagnostics
from ns_persistence.types import (
    CommonIntegerNormalFlag,
    ExactComplexInterval,
    ExactRational,
    ExactSparseFourierField,
    ExactVectorInterval,
    FourierMode,
    FourierSupport,
    FourierTriad,
    LatticeRank,
    ModeNetworkConnectedFlag,
    PrimitiveIntegerNormal,
    RationalIntervalBounds,
)

VISCOSITY = Fraction(1, 100)
AMPLITUDE = Fraction(39, 10)
THREE_DIMENSIONAL_ENERGY_FRACTION = Fraction(1, 20)
VERTICAL_PAIR_ENERGY_SHARE = Fraction(1, 25)
OBLIQUE_PAIR_ENERGY_SHARE = Fraction(1, 100)
K3 = Fraction(323, 1_000)
G3 = Fraction(219, 500)
EMBEDDING_H2_LIMIT = Fraction(335, 1_000)
H3_RADIUS = Fraction(10)
EPSILON3 = Fraction(43, 10)
CONTROL_SLOPE = Fraction(6)
TARGET_TIME = Fraction(1, 1_000_000)
CONTROL_THEOREM_TIME = Fraction(1, 900_000)
LATTICE_CUTOFF = 4
EXPECTED_INITIAL_MODE_COUNT = 10
EXPECTED_RESIDUAL_ORDERED_PAIR_COUNT = 100
EXPECTED_LINEARIZED_ORDERED_PAIR_COUNT = 900
EXPECTED_RESIDUAL_SUPPORT_SIZE = 45
EXPECTED_LINEARIZED_SUPPORT_SIZE = 119
INITIAL_TRIADS: tuple[FourierTriad, FourierTriad] = (
    ((1, 0, 0), (0, 1, 0), (-1, -1, 0)),
    ((1, 0, 0), (0, 0, 1), (-1, 0, -1)),
)
REPRESENTATIVE_SUPPORT: FourierSupport = (
    (0, 0, 1),
    (0, 1, 0),
    (1, 0, 0),
    (1, 0, 1),
    (1, 1, 0),
)
INITIAL_SUPPORT: FourierSupport = tuple(
    sorted(
        (
            *REPRESENTATIVE_SUPPORT,
            *((-mode[0], -mode[1], -mode[2]) for mode in REPRESENTATIVE_SUPPORT),
        )
    )
)


class GenuinelyThreeDimensionalCertificateError(ArithmeticError):
    pass


class _GenuinelyThreeDimensionalCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class GenuinelyThreeDimensionalPersistenceCertificate(_GenuinelyThreeDimensionalCertificateModel):
    pi: RationalIntervalBounds
    modal_ratio: RationalIntervalBounds
    inverse_sqrt_volume: RationalIntervalBounds
    initial_support: FourierSupport
    support_rank: LatticeRank
    determinant_witness: ExactRational
    has_common_normal: CommonIntegerNormalFlag
    connected: ModeNetworkConnectedFlag
    off_base_lattice_energy_fraction: ExactRational
    shape_kinetic_energy: ExactRational
    datum_kinetic_energy: ExactRational
    diagnostics: SparseDiagnosticIntervals
    h1_squared_lower_margin: ExactRational
    h3_squared_upper_margin: ExactRational
    h4_squared_upper_margin: ExactRational
    h5_squared_upper_margin: ExactRational
    residual_h3_squared_upper_margin: ExactRational
    enstrophy_production_lower_margin: ExactRational
    q_initial_lower_margin: ExactRational
    initial_efficiency_lower: ExactRational
    initial_efficiency_derivative_lower: ExactRational
    embedding_h2_squared_upper: ExactRational
    k3: ExactRational
    g3: ExactRational
    h3_radius: ExactRational
    epsilon3: ExactRational
    linear_coefficient_upper: ExactRational
    control_supersolution_margin: ExactRational
    target_time: ExactRational
    control_theorem_time: ExactRational
    h3_control_upper: ExactRational
    h3_radius_margin: ExactRational
    q_lipschitz_upper: ExactRational
    q_drift_upper: ExactRational
    q_time_lower: ExactRational
    q_time_margin: ExactRational
    enstrophy_time_lower: ExactRational

    @model_validator(mode="after")
    def evidence_matches_canonical_replay(self) -> Self:
        _validate_canonical_certificate_replay(self)
        return self


def _require_positive(value: ExactRational, statement: str) -> None:
    if value <= 0:
        raise GenuinelyThreeDimensionalCertificateError(statement)


def _determinant(
    first: FourierMode,
    second: FourierMode,
    third: FourierMode,
) -> ExactRational:
    return Fraction(
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


def _canonical_representative(mode: FourierMode) -> FourierMode:
    first_nonzero = next(component for component in mode if component != 0)
    if first_nonzero > 0:
        return mode
    return (-mode[0], -mode[1], -mode[2])


def _actual_representative_support(support: FourierSupport) -> FourierSupport:
    return tuple(sorted({_canonical_representative(mode) for mode in support}))


def _actual_closed_triad_edges(support: FourierSupport) -> tuple[FourierTriad, ...]:
    edges: set[FourierTriad] = set()
    for candidate in combinations(support, 3):
        triad: FourierTriad = (candidate[0], candidate[1], candidate[2])
        if not is_closed_triad(triad):
            continue
        representatives = tuple(
            sorted({_canonical_representative(mode) for mode in triad})
        )
        if len(representatives) == 3:
            edges.add((representatives[0], representatives[1], representatives[2]))
    return tuple(sorted(edges))


def _actual_support_is_connected(
    support: FourierSupport,
    edges: tuple[FourierTriad, ...],
) -> ModeNetworkConnectedFlag:
    if not support:
        return False
    visited = {support[0]}
    while True:
        expanded = set(visited)
        for edge in edges:
            if visited.intersection(edge):
                expanded.update(edge)
        if expanded == visited:
            return visited == set(support)
        visited = expanded


def _actual_determinant_witness(support: FourierSupport) -> ExactRational:
    witnesses = tuple(
        abs(_determinant(candidate[0], candidate[1], candidate[2]))
        for candidate in combinations(support, 3)
        if _determinant(candidate[0], candidate[1], candidate[2]) != 0
    )
    return min(witnesses, default=Fraction(0))


def _coefficient_is_exact_zero(coefficient: ExactVectorInterval) -> bool:
    zero = zero_complex_interval()
    return all(component == zero for component in coefficient)


def _actual_off_base_shape_energy(
    velocity: ExactSparseFourierField,
    base_normal: PrimitiveIntegerNormal,
) -> RationalIntervalBounds:
    energy = point_interval(Fraction(0))
    for mode, coefficient in velocity.items():
        if (
            base_normal[0] * mode[0]
            + base_normal[1] * mode[1]
            + base_normal[2] * mode[2]
            != 0
        ):
            energy = add_intervals(
                energy,
                scale_interval(vector_abs_squared(coefficient), Fraction(1, 2)),
            )
    return scale_interval(energy, Fraction(1) / AMPLITUDE**2)


def _arctangent_bounds(reciprocal: int, term_count: int) -> RationalIntervalBounds:
    partial_sum = Fraction(0)
    for term_index in range(term_count):
        sign = 1 if term_index % 2 == 0 else -1
        denominator = (2 * term_index + 1) * reciprocal ** (2 * term_index + 1)
        partial_sum += Fraction(sign, denominator)
    next_sign = 1 if term_count % 2 == 0 else -1
    next_denominator = (2 * term_count + 1) * reciprocal ** (2 * term_count + 1)
    next_partial_sum = partial_sum + Fraction(next_sign, next_denominator)
    return min(partial_sum, next_partial_sum), max(partial_sum, next_partial_sum)


def _pi_interval() -> RationalIntervalBounds:
    arctangent_fifth = _arctangent_bounds(5, 12)
    arctangent_two_hundred_thirty_ninth = _arctangent_bounds(239, 5)
    return (
        16 * arctangent_fifth[0] - 4 * arctangent_two_hundred_thirty_ninth[1],
        16 * arctangent_fifth[1] - 4 * arctangent_two_hundred_thirty_ninth[0],
    )


def _modal_ratio_interval() -> RationalIntervalBounds:
    return scale_interval(
        subtract_intervals(
            sqrt_interval(point_interval(Fraction(17))),
            point_interval(Fraction(1)),
        ),
        Fraction(1, 8),
    )


def _real_complex(value: RationalIntervalBounds) -> ExactComplexInterval:
    return value, point_interval(Fraction(0))


def _imaginary_complex(value: RationalIntervalBounds) -> ExactComplexInterval:
    return point_interval(Fraction(0)), value


def _scale_coefficient(
    coefficient: ExactVectorInterval,
    scalar: ExactRational,
) -> ExactVectorInterval:
    scalar_interval = point_interval(scalar)
    return (
        (
            multiply_intervals(coefficient[0][0], scalar_interval),
            multiply_intervals(coefficient[0][1], scalar_interval),
        ),
        (
            multiply_intervals(coefficient[1][0], scalar_interval),
            multiply_intervals(coefficient[1][1], scalar_interval),
        ),
        (
            multiply_intervals(coefficient[2][0], scalar_interval),
            multiply_intervals(coefficient[2][1], scalar_interval),
        ),
    )


def _canonical_genuinely_3d_initial_velocity() -> ExactSparseFourierField:
    modal_ratio = _modal_ratio_interval()
    two_plus_modal_ratio = add_intervals(
        point_interval(Fraction(2)),
        modal_ratio,
    )
    planar_component = sqrt_interval(
        divide_intervals(
            point_interval(Fraction(19)),
            scale_interval(two_plus_modal_ratio, Fraction(40)),
        )
    )
    planar_oblique_root = sqrt_interval(
        divide_intervals(
            scale_interval(modal_ratio, Fraction(19)),
            scale_interval(two_plus_modal_ratio, Fraction(20)),
        )
    )
    square_root_two = sqrt_interval(point_interval(Fraction(2)))
    planar_oblique_vertical = divide_intervals(
        planar_oblique_root,
        square_root_two,
    )
    vertical_pair_amplitude = sqrt_interval(point_interval(VERTICAL_PAIR_ENERGY_SHARE))
    vertical_component = divide_intervals(vertical_pair_amplitude, square_root_two)
    oblique_pair_amplitude = sqrt_interval(point_interval(OBLIQUE_PAIR_ENERGY_SHARE))
    oblique_horizontal_component = divide_intervals(
        oblique_pair_amplitude,
        square_root_two,
    )
    zero = zero_complex_interval()
    positive_modes: ExactSparseFourierField = {
        (0, 0, 1): (
            _imaginary_complex(negate_interval(vertical_component)),
            _real_complex(negate_interval(vertical_component)),
            zero,
        ),
        (0, 1, 0): (
            _real_complex(planar_component),
            zero,
            _imaginary_complex(planar_component),
        ),
        (1, 0, 0): (
            zero,
            _real_complex(planar_component),
            _imaginary_complex(planar_component),
        ),
        (1, 0, 1): (
            _imaginary_complex(scale_interval(oblique_pair_amplitude, Fraction(1, 2))),
            _real_complex(negate_interval(oblique_horizontal_component)),
            _imaginary_complex(scale_interval(oblique_pair_amplitude, Fraction(-1, 2))),
        ),
        (1, 1, 0): (
            _imaginary_complex(scale_interval(planar_oblique_root, Fraction(-1, 2))),
            _imaginary_complex(scale_interval(planar_oblique_root, Fraction(1, 2))),
            _real_complex(planar_oblique_vertical),
        ),
    }
    field = {
        mode: _scale_coefficient(coefficient, AMPLITUDE)
        for mode, coefficient in positive_modes.items()
    }
    for mode, coefficient in tuple(field.items()):
        negative_mode = (-mode[0], -mode[1], -mode[2])
        field[negative_mode] = (
            complex_conjugate(coefficient[0]),
            complex_conjugate(coefficient[1]),
            complex_conjugate(coefficient[2]),
        )
    return dict(sorted(field.items()))


def exact_genuinely_3d_initial_velocity() -> ExactSparseFourierField:
    return dict(_canonical_genuinely_3d_initial_velocity())


def _lattice_sum_upper(power: int, cutoff: int) -> ExactRational:
    lattice_sum = Fraction(0)
    for first in range(-cutoff, cutoff + 1):
        for second in range(-cutoff, cutoff + 1):
            for third in range(-cutoff, cutoff + 1):
                squared_length = first**2 + second**2 + third**2
                if squared_length > 0:
                    lattice_sum += Fraction(1, squared_length ** (power // 2))
    if power == 4:
        return lattice_sum + Fraction(24, cutoff) + Fraction(2, 3 * cutoff**3)
    raise GenuinelyThreeDimensionalCertificateError(
        "lattice embedding replay supports only power four"
    )


def _q_lipschitz_upper() -> ExactRational:
    radius = H3_RADIUS
    embedding = EMBEDDING_H2_LIMIT
    vorticity_time_derivative = VISCOSITY * radius + 2 * embedding * radius**2
    vorticity_time_derivative_lipschitz = VISCOSITY + 4 * embedding * radius
    enstrophy = radius**2 / 2
    enstrophy_lipschitz = radius
    enstrophy_production = embedding * radius**3 + VISCOSITY * radius**2
    enstrophy_production_lipschitz = 3 * embedding * radius**2 + 2 * VISCOSITY * radius
    second_enstrophy_derivative = vorticity_time_derivative * (
        3 * embedding * radius**2 + 2 * VISCOSITY * radius
    )
    second_enstrophy_derivative_lipschitz = (
        3 * embedding * vorticity_time_derivative_lipschitz * radius**2
        + 6 * embedding * radius * vorticity_time_derivative
        + 2 * VISCOSITY * vorticity_time_derivative
        + 2 * VISCOSITY * radius * vorticity_time_derivative_lipschitz
    )
    return (
        enstrophy_lipschitz * second_enstrophy_derivative
        + enstrophy * second_enstrophy_derivative_lipschitz
        + 4 * enstrophy_production * enstrophy_production_lipschitz
    )


def _validate_canonical_certificate_replay(
    certificate: GenuinelyThreeDimensionalPersistenceCertificate,
) -> None:
    pi = _pi_interval()
    modal_ratio = _modal_ratio_interval()
    side_length = scale_interval(pi, Fraction(2))
    volume = multiply_intervals(multiply_intervals(side_length, side_length), side_length)
    inverse_sqrt_volume = divide_intervals(
        point_interval(Fraction(1)),
        sqrt_interval(volume),
    )
    velocity = _canonical_genuinely_3d_initial_velocity()
    actual_support: FourierSupport = tuple(sorted(velocity))
    representative_support = _actual_representative_support(actual_support)
    closed_triad_edges = _actual_closed_triad_edges(actual_support)
    support_rank = integer_lattice_rank(representative_support)
    determinant_witness = _actual_determinant_witness(representative_support)
    has_common_normal = primitive_integer_normal(representative_support) is not None
    connected = _actual_support_is_connected(representative_support, closed_triad_edges)
    diagnostics = evaluate_sparse_diagnostics(
        velocity,
        inverse_sqrt_volume,
        side_length,
        VISCOSITY,
    )

    if (
        len(actual_support) != EXPECTED_INITIAL_MODE_COUNT
        or actual_support != INITIAL_SUPPORT
        or (0, 0, 0) in actual_support
        or any(_coefficient_is_exact_zero(coefficient) for coefficient in velocity.values())
        or support_rank != 3
        or determinant_witness != 1
        or has_common_normal
        or not connected
    ):
        raise ValueError("private canonical datum failed canonical replay")
    if (
        diagnostics.initial_support != actual_support
        or diagnostics.residual_ordered_pair_count != EXPECTED_RESIDUAL_ORDERED_PAIR_COUNT
        or diagnostics.linearized_ordered_pair_count != EXPECTED_LINEARIZED_ORDERED_PAIR_COUNT
        or len(diagnostics.residual_support) != EXPECTED_RESIDUAL_SUPPORT_SIZE
        or len(diagnostics.linearized_support) != EXPECTED_LINEARIZED_SUPPORT_SIZE
    ):
        raise ValueError("private sparse diagnostics failed canonical replay")

    off_base_lattice_energy_fraction = VERTICAL_PAIR_ENERGY_SHARE + OBLIQUE_PAIR_ENERGY_SHARE
    shape_kinetic_energy = Fraction(19, 20) + off_base_lattice_energy_fraction
    datum_kinetic_energy = AMPLITUDE**2 * shape_kinetic_energy
    actual_shape_kinetic_energy = scale_interval(
        diagnostics.kinetic_energy,
        Fraction(1) / AMPLITUDE**2,
    )
    base_normals = tuple(
        normal
        for edge in closed_triad_edges
        if (normal := primitive_integer_normal(edge)) is not None
    )
    if not base_normals:
        raise ValueError("private canonical datum has no base triad during canonical replay")
    actual_off_base_energy = _actual_off_base_shape_energy(velocity, min(base_normals))
    if (
        shape_kinetic_energy != 1
        or off_base_lattice_energy_fraction != THREE_DIMENSIONAL_ENERGY_FRACTION
        or not diagnostics.kinetic_energy[0]
        <= datum_kinetic_energy
        <= diagnostics.kinetic_energy[1]
        or not actual_shape_kinetic_energy[0]
        <= shape_kinetic_energy
        <= actual_shape_kinetic_energy[1]
        or not actual_off_base_energy[0]
        <= off_base_lattice_energy_fraction
        <= actual_off_base_energy[1]
    ):
        raise ValueError("private normalization evidence failed canonical replay")

    h1_squared_lower_margin = diagnostics.h1_squared[0] - 25
    h3_squared_upper_margin = 9**2 - diagnostics.h3_squared[1]
    h4_squared_upper_margin = 11**2 - diagnostics.h4_squared[1]
    h5_squared_upper_margin = 14**2 - diagnostics.h5_squared[1]
    residual_h3_squared_upper_margin = EPSILON3**2 - diagnostics.residual_h3_squared[1]
    enstrophy_production_lower_margin = diagnostics.enstrophy_production[0]
    q_initial_lower_margin = diagnostics.q[0] - 14
    initial_efficiency_lower = diagnostics.critical_efficiency[0]
    initial_efficiency_derivative_lower = diagnostics.critical_efficiency_derivative[0]
    volume_lower = side_length[0] ** 3
    embedding_h2_squared_upper = _lattice_sum_upper(4, LATTICE_CUTOFF) / volume_lower
    linear_coefficient_upper = -VISCOSITY + G3 * 9 + K3 * 11
    extended_control = CONTROL_SLOPE * CONTROL_THEOREM_TIME
    control_rhs_upper = (
        EPSILON3 + linear_coefficient_upper * extended_control + G3 * extended_control**2
    )
    control_supersolution_margin = CONTROL_SLOPE - control_rhs_upper
    h3_control_upper = CONTROL_SLOPE * TARGET_TIME
    h3_radius_margin = H3_RADIUS - (9 + h3_control_upper)
    q_lipschitz_upper = _q_lipschitz_upper()
    q_drift_upper = q_lipschitz_upper * h3_control_upper
    q_time_lower = diagnostics.q[0] - q_drift_upper
    q_time_margin = q_time_lower - 10
    enstrophy_time_lower = (Fraction(5) - h3_control_upper) ** 2 / 2

    if (
        certificate.pi != pi
        or certificate.modal_ratio != modal_ratio
        or certificate.inverse_sqrt_volume != inverse_sqrt_volume
        or certificate.initial_support != actual_support
        or certificate.support_rank != support_rank
        or certificate.determinant_witness != determinant_witness
        or certificate.has_common_normal != has_common_normal
        or certificate.connected != connected
        or certificate.off_base_lattice_energy_fraction != off_base_lattice_energy_fraction
        or certificate.shape_kinetic_energy != shape_kinetic_energy
        or certificate.datum_kinetic_energy != datum_kinetic_energy
        or certificate.diagnostics != diagnostics
    ):
        raise ValueError("certificate datum evidence must match canonical replay")
    if (
        certificate.h1_squared_lower_margin != h1_squared_lower_margin
        or certificate.h3_squared_upper_margin != h3_squared_upper_margin
        or certificate.h4_squared_upper_margin != h4_squared_upper_margin
        or certificate.h5_squared_upper_margin != h5_squared_upper_margin
        or certificate.residual_h3_squared_upper_margin != residual_h3_squared_upper_margin
        or certificate.enstrophy_production_lower_margin != enstrophy_production_lower_margin
        or certificate.q_initial_lower_margin != q_initial_lower_margin
        or certificate.initial_efficiency_lower != initial_efficiency_lower
        or certificate.initial_efficiency_derivative_lower != initial_efficiency_derivative_lower
        or certificate.embedding_h2_squared_upper != embedding_h2_squared_upper
    ):
        raise ValueError("certificate analytic bounds must match canonical replay")
    if (
        certificate.k3 != K3
        or certificate.g3 != G3
        or certificate.h3_radius != H3_RADIUS
        or certificate.epsilon3 != EPSILON3
        or certificate.linear_coefficient_upper != linear_coefficient_upper
        or certificate.control_supersolution_margin != control_supersolution_margin
        or certificate.target_time != TARGET_TIME
        or certificate.control_theorem_time != CONTROL_THEOREM_TIME
        or certificate.h3_control_upper != h3_control_upper
        or certificate.h3_radius_margin != h3_radius_margin
        or certificate.q_lipschitz_upper != q_lipschitz_upper
        or certificate.q_drift_upper != q_drift_upper
        or certificate.q_time_lower != q_time_lower
        or certificate.q_time_margin != q_time_margin
        or certificate.enstrophy_time_lower != enstrophy_time_lower
    ):
        raise ValueError("certificate persistence bounds must match canonical replay")

    positive_margins = (
        h1_squared_lower_margin,
        h3_squared_upper_margin,
        h4_squared_upper_margin,
        h5_squared_upper_margin,
        residual_h3_squared_upper_margin,
        enstrophy_production_lower_margin,
        q_initial_lower_margin,
        initial_efficiency_lower,
        initial_efficiency_derivative_lower,
        EMBEDDING_H2_LIMIT**2 - embedding_h2_squared_upper,
        Fraction(8) - linear_coefficient_upper,
        control_supersolution_margin,
        h3_radius_margin,
        q_time_margin,
        enstrophy_time_lower,
    )
    if (
        any(margin <= 0 for margin in positive_margins)
        or TARGET_TIME <= 0
        or TARGET_TIME >= CONTROL_THEOREM_TIME
        or q_lipschitz_upper != Fraction(6_758_649, 20)
    ):
        raise ValueError("certificate strict inequalities failed canonical replay")


def certify_genuinely_3d_persistence() -> GenuinelyThreeDimensionalPersistenceCertificate:
    pi = _pi_interval()
    modal_ratio = _modal_ratio_interval()
    side_length = scale_interval(pi, Fraction(2))
    volume = multiply_intervals(multiply_intervals(side_length, side_length), side_length)
    inverse_sqrt_volume = divide_intervals(
        point_interval(Fraction(1)),
        sqrt_interval(volume),
    )
    velocity = exact_genuinely_3d_initial_velocity()
    actual_support = tuple(sorted(velocity))
    if (
        len(actual_support) != EXPECTED_INITIAL_MODE_COUNT
        or (0, 0, 0) in actual_support
        or any(_coefficient_is_exact_zero(coefficient) for coefficient in velocity.values())
    ):
        raise GenuinelyThreeDimensionalCertificateError(
            "evaluated velocity must exactly match the canonical datum"
        )
    representative_support = _actual_representative_support(actual_support)
    closed_triad_edges = _actual_closed_triad_edges(actual_support)
    support_rank = integer_lattice_rank(representative_support)
    has_common_normal = primitive_integer_normal(representative_support) is not None
    determinant_witness = _actual_determinant_witness(representative_support)
    connected = _actual_support_is_connected(representative_support, closed_triad_edges)
    canonical_velocity = _canonical_genuinely_3d_initial_velocity()
    if (
        actual_support != INITIAL_SUPPORT
        or velocity != canonical_velocity
    ):
        raise GenuinelyThreeDimensionalCertificateError(
            "evaluated velocity must exactly match the canonical datum"
        )
    if determinant_witness != 1 or support_rank != 3 or has_common_normal or not connected:
        raise GenuinelyThreeDimensionalCertificateError(
            "evaluated velocity must exactly match the canonical datum"
        )
    diagnostics = evaluate_sparse_diagnostics(
        velocity,
        inverse_sqrt_volume,
        side_length,
        VISCOSITY,
    )

    if (
        diagnostics.initial_support != actual_support
        or diagnostics.residual_ordered_pair_count
        != EXPECTED_RESIDUAL_ORDERED_PAIR_COUNT
        or diagnostics.linearized_ordered_pair_count
        != EXPECTED_LINEARIZED_ORDERED_PAIR_COUNT
        or len(diagnostics.residual_support) != EXPECTED_RESIDUAL_SUPPORT_SIZE
        or len(diagnostics.linearized_support) != EXPECTED_LINEARIZED_SUPPORT_SIZE
    ):
        raise GenuinelyThreeDimensionalCertificateError(
            "sparse diagnostic accounting must match the evaluated canonical datum"
        )

    off_base_lattice_energy_fraction = VERTICAL_PAIR_ENERGY_SHARE + OBLIQUE_PAIR_ENERGY_SHARE
    shape_kinetic_energy = Fraction(19, 20) + off_base_lattice_energy_fraction
    datum_kinetic_energy = AMPLITUDE**2 * shape_kinetic_energy
    if (
        shape_kinetic_energy != 1
        or off_base_lattice_energy_fraction != THREE_DIMENSIONAL_ENERGY_FRACTION
    ):
        raise GenuinelyThreeDimensionalCertificateError(
            "signed-pair energy shares must normalize the exact unit shape"
        )
    if not diagnostics.kinetic_energy[0] <= datum_kinetic_energy <= diagnostics.kinetic_energy[1]:
        raise GenuinelyThreeDimensionalCertificateError(
            "unit-shape normalization must enclose exact datum kinetic energy"
        )
    actual_shape_kinetic_energy = scale_interval(
        diagnostics.kinetic_energy,
        Fraction(1) / AMPLITUDE**2,
    )
    base_normals = tuple(
        normal
        for edge in closed_triad_edges
        if (normal := primitive_integer_normal(edge)) is not None
    )
    if not base_normals:
        raise GenuinelyThreeDimensionalCertificateError(
            "evaluated velocity must contain a rank-two base triad"
        )
    actual_off_base_energy = _actual_off_base_shape_energy(
        velocity,
        min(base_normals),
    )
    if not (
        actual_shape_kinetic_energy[0]
        <= shape_kinetic_energy
        <= actual_shape_kinetic_energy[1]
        and actual_off_base_energy[0]
        <= off_base_lattice_energy_fraction
        <= actual_off_base_energy[1]
    ):
        raise GenuinelyThreeDimensionalCertificateError(
            "evaluated velocity must enclose its exact normalization and off-base energy"
        )
    h1_squared_lower_margin = diagnostics.h1_squared[0] - 25
    h3_squared_upper_margin = 9**2 - diagnostics.h3_squared[1]
    h4_squared_upper_margin = 11**2 - diagnostics.h4_squared[1]
    h5_squared_upper_margin = 14**2 - diagnostics.h5_squared[1]
    residual_h3_squared_upper_margin = EPSILON3**2 - diagnostics.residual_h3_squared[1]
    enstrophy_production_lower_margin = diagnostics.enstrophy_production[0]
    q_initial_lower_margin = diagnostics.q[0] - 14
    _require_positive(h1_squared_lower_margin, "initial H1 norm must exceed five")
    _require_positive(h3_squared_upper_margin, "initial H3 norm must be below nine")
    _require_positive(h4_squared_upper_margin, "initial H4 norm must be below eleven")
    _require_positive(h5_squared_upper_margin, "initial H5 norm must be below fourteen")
    _require_positive(
        residual_h3_squared_upper_margin,
        "constant-approximant residual H3 norm must be below 43/10",
    )
    _require_positive(
        enstrophy_production_lower_margin,
        "initial enstrophy production must be positive",
    )
    _require_positive(q_initial_lower_margin, "initial Q must exceed fourteen")
    _require_positive(
        diagnostics.critical_efficiency[0],
        "initial critical efficiency must be positive",
    )
    _require_positive(
        diagnostics.critical_efficiency_derivative[0],
        "initial critical-efficiency derivative must be positive",
    )

    volume_lower = side_length[0] ** 3
    embedding_h2_squared_upper = _lattice_sum_upper(4, LATTICE_CUTOFF) / volume_lower
    _require_positive(
        EMBEDDING_H2_LIMIT**2 - embedding_h2_squared_upper,
        "homogeneous H2 embedding constant must be below 335/1000",
    )
    linear_coefficient_upper = -VISCOSITY + G3 * 9 + K3 * 11
    _require_positive(
        Fraction(8) - linear_coefficient_upper,
        "MPP linear control coefficient must be below eight",
    )
    if TARGET_TIME <= 0 or TARGET_TIME >= CONTROL_THEOREM_TIME:
        raise GenuinelyThreeDimensionalCertificateError(
            "target time must be positive and shorter than the control theorem interval"
        )
    extended_control = CONTROL_SLOPE * CONTROL_THEOREM_TIME
    control_rhs_upper = (
        EPSILON3 + linear_coefficient_upper * extended_control + G3 * extended_control**2
    )
    control_supersolution_margin = CONTROL_SLOPE - control_rhs_upper
    _require_positive(
        control_supersolution_margin,
        "Rbar(t)=6t must be a strict MPP control supersolution",
    )
    h3_control_upper = CONTROL_SLOPE * TARGET_TIME
    h3_radius_margin = H3_RADIUS - (9 + h3_control_upper)
    _require_positive(
        h3_radius_margin,
        "controlled solution must remain inside the H3 radius-ten ball",
    )
    q_lipschitz_upper = _q_lipschitz_upper()
    if q_lipschitz_upper != Fraction(6_758_649, 20):
        raise GenuinelyThreeDimensionalCertificateError(
            "audited Q Lipschitz constant replay changed"
        )
    q_drift_upper = q_lipschitz_upper * h3_control_upper
    q_time_lower = diagnostics.q[0] - q_drift_upper
    q_time_margin = q_time_lower - 10
    _require_positive(q_time_margin, "Q(t) must exceed ten on the target interval")
    enstrophy_time_lower = (Fraction(5) - h3_control_upper) ** 2 / 2
    _require_positive(
        enstrophy_time_lower,
        "enstrophy must stay positive on the target interval",
    )

    return GenuinelyThreeDimensionalPersistenceCertificate(
        pi=pi,
        modal_ratio=modal_ratio,
        inverse_sqrt_volume=inverse_sqrt_volume,
        initial_support=actual_support,
        support_rank=support_rank,
        determinant_witness=determinant_witness,
        has_common_normal=has_common_normal,
        connected=connected,
        off_base_lattice_energy_fraction=off_base_lattice_energy_fraction,
        shape_kinetic_energy=shape_kinetic_energy,
        datum_kinetic_energy=datum_kinetic_energy,
        diagnostics=diagnostics,
        h1_squared_lower_margin=h1_squared_lower_margin,
        h3_squared_upper_margin=h3_squared_upper_margin,
        h4_squared_upper_margin=h4_squared_upper_margin,
        h5_squared_upper_margin=h5_squared_upper_margin,
        residual_h3_squared_upper_margin=residual_h3_squared_upper_margin,
        enstrophy_production_lower_margin=enstrophy_production_lower_margin,
        q_initial_lower_margin=q_initial_lower_margin,
        initial_efficiency_lower=diagnostics.critical_efficiency[0],
        initial_efficiency_derivative_lower=(diagnostics.critical_efficiency_derivative[0]),
        embedding_h2_squared_upper=embedding_h2_squared_upper,
        k3=K3,
        g3=G3,
        h3_radius=H3_RADIUS,
        epsilon3=EPSILON3,
        linear_coefficient_upper=linear_coefficient_upper,
        control_supersolution_margin=control_supersolution_margin,
        target_time=TARGET_TIME,
        control_theorem_time=CONTROL_THEOREM_TIME,
        h3_control_upper=h3_control_upper,
        h3_radius_margin=h3_radius_margin,
        q_lipschitz_upper=q_lipschitz_upper,
        q_drift_upper=q_drift_upper,
        q_time_lower=q_time_lower,
        q_time_margin=q_time_margin,
        enstrophy_time_lower=enstrophy_time_lower,
    )
