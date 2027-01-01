from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_threshold_crossing_sign_indefinite as crossing
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)

type Rational = Fraction
type RationalVector = tuple[Rational, ...]
type ExactField = crossing.ExactField
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type RayCoordinate = Annotated[Fraction, Field(gt=-3)]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "finite-observation-amplitude-bridge.md"
)
SOURCE_INDEX_PATH = Path(__file__).resolve().parents[1] / "sources" / "README.md"


def _require_nonzero(value: Rational) -> Rational:
    if value == 0:
        raise ValueError("the amplitude inverse requires a nonzero B rate")
    return value


type NonzeroRational = Annotated[Fraction, AfterValidator(_require_nonzero)]


class ShapeRatePacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    stretching: PositiveRational
    dissipation: PositiveRational
    kinetic_energy: PositiveRational
    rate_b: Rational
    rate_c: Rational
    ray: RayCoordinate
    projected_shape_norm: NonnegativeRational
    source_norm_factor: PositiveRational

    @model_validator(mode="after")
    def satisfies_interpolation_bound(self) -> Self:
        if 2 * self.dissipation * self.kinetic_energy < 1:
            raise ValueError("unit-enstrophy shapes require 2 D K >= 1")
        return self


class NondegenerateShapeRatePacket(ShapeRatePacket):
    rate_b: NonzeroRational


class ObservationEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kappa: PositiveRational
    source_bound: NonnegativeRational
    covector_remainder: NonnegativeRational
    velocity_remainder: NonnegativeRational


class QuadraticInversePacket(ObservationEnvelope):
    beta: PositiveRational
    cutoff: PositiveRational
    observation_norm: NonnegativeRational


class CurrentUnforcedThresholdPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    first_eigenvalue: PositiveRational
    criterion_constant: PositiveRational
    mesh: PositiveRational
    modal_bound: NonnegativeRational
    initial_norm: PositiveRational


class BernsteinThresholdPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    criterion_constant: PositiveRational
    mesh: PositiveRational
    comparison_constant: PositiveRational
    energy_bound_squared: NonnegativeRational


class LowModeKineticPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    stretching: PositiveRational
    dissipation: PositiveRational
    ray: RayCoordinate
    projected_kinetic_energy: NonnegativeRational
    projected_enstrophy: NonnegativeRational
    nonlinear_flux: Rational


def _full_shape_rate(packet: ShapeRatePacket) -> Rational:
    covector_on_nonlinearity = 2 * packet.stretching * packet.rate_b
    covector_on_laplacian = packet.dissipation * (2 * packet.rate_b - packet.rate_c)
    nonlinear_coefficient = (packet.ray + 3) * packet.dissipation / (3 * packet.stretching)
    return -covector_on_laplacian + nonlinear_coefficient * covector_on_nonlinearity


def _reduced_shape_rate(packet: ShapeRatePacket) -> Rational:
    return packet.dissipation * (packet.rate_c + Fraction(2, 3) * packet.ray * packet.rate_b)


def _physical_amplitude(packet: ShapeRatePacket) -> Rational:
    return packet.viscosity * packet.dissipation * (packet.ray + 3) / (3 * packet.stretching)


def _recovered_amplitude(packet: NondegenerateShapeRatePacket) -> Rational:
    shape_rate = _full_shape_rate(packet)
    return (
        packet.viscosity
        / packet.stretching
        * (
            packet.dissipation
            + (shape_rate - packet.dissipation * packet.rate_c) / (2 * packet.rate_b)
        )
    )


def _modal_norm(packet: ShapeRatePacket) -> Rational:
    return packet.source_norm_factor * _physical_amplitude(packet) * packet.projected_shape_norm


def _aggregate_pointwise_bound(packet: ObservationEnvelope) -> Rational:
    linear_error = packet.velocity_remainder + packet.kappa * packet.covector_remainder
    constant_error = packet.covector_remainder * packet.velocity_remainder
    return (
        packet.kappa * packet.source_bound * packet.source_bound
        + linear_error * packet.source_bound
        + constant_error
    )


def _aligned_scalar_value(packet: ObservationEnvelope) -> Rational:
    transported_covector = packet.source_bound + packet.covector_remainder
    material_velocity = packet.kappa * packet.source_bound + packet.velocity_remainder
    return transported_covector * material_velocity


def _root_observation_norm(packet: QuadraticInversePacket) -> Rational:
    linear_error = packet.velocity_remainder + packet.kappa * packet.covector_remainder
    constant_error = packet.covector_remainder * packet.velocity_remainder
    return (
        packet.kappa * packet.beta * packet.source_bound**2
        - linear_error * packet.source_bound
        - constant_error
    ) / packet.cutoff


def _root_explicit_envelope(packet: QuadraticInversePacket) -> Rational:
    return (
        packet.kappa * (1 + packet.beta) * packet.source_bound**2
        - packet.cutoff * packet.observation_norm
    )


def _current_unforced_threshold(packet: CurrentUnforcedThresholdPacket) -> bool:
    observation_scale_squared = packet.criterion_constant * packet.modal_bound**2
    left_side = max(
        packet.viscosity * packet.first_eigenvalue,
        observation_scale_squared**2 / packet.viscosity**3,
        packet.criterion_constant * packet.initial_norm**4 / packet.viscosity**3,
    )
    right_side = packet.viscosity / (4 * packet.criterion_constant * packet.mesh * packet.mesh)
    return left_side <= right_side


def _reduced_current_unforced_threshold(packet: CurrentUnforcedThresholdPacket) -> bool:
    mesh_condition = packet.mesh**2 <= 1 / (4 * packet.criterion_constant * packet.first_eigenvalue)
    modal_condition = packet.modal_bound**4 <= packet.viscosity**4 / (
        4 * packet.criterion_constant**3 * packet.mesh**2
    )
    initial_condition = packet.mesh**2 <= packet.viscosity**4 / (
        4 * packet.criterion_constant**2 * packet.initial_norm**4
    )
    return mesh_condition and modal_condition and initial_condition


def _exact_square_root(value: PositiveRational) -> Rational:
    numerator = isqrt(value.numerator)
    denominator = isqrt(value.denominator)
    if numerator * numerator != value.numerator or denominator * denominator != value.denominator:
        raise ValueError("the exact test threshold requires a rational square root")
    return Fraction(numerator, denominator)


def _current_modal_ceiling_squared(packet: CurrentUnforcedThresholdPacket) -> Rational:
    constant_root = _exact_square_root(packet.criterion_constant)
    return packet.viscosity**2 / (2 * packet.criterion_constant * constant_root * packet.mesh)


def _kinetic_rate(packet: ShapeRatePacket) -> Rational:
    return -1 - Fraction(2, 3) * packet.dissipation * packet.ray * packet.kinetic_energy


def _kinetic_log_rate(packet: ShapeRatePacket) -> Rational:
    return -Fraction(2, 3) * packet.dissipation * packet.ray - 1 / packet.kinetic_energy


def _kinetic_recovered_amplitude(packet: ShapeRatePacket) -> Rational:
    correction = (_kinetic_rate(packet) + 1) / (2 * packet.dissipation * packet.kinetic_energy)
    return packet.viscosity * packet.dissipation / packet.stretching * (1 - correction)


def _amplitude_jacobian_norm_squared(packet: ShapeRatePacket) -> Rational:
    scale = Fraction(2, 3) * packet.dissipation
    return scale**2 * (packet.rate_b**2 + packet.kinetic_energy**2)


def _bernstein_modal_bound_squared(packet: BernsteinThresholdPacket) -> Rational:
    return packet.comparison_constant * packet.energy_bound_squared / packet.mesh**2


def _bernstein_small_data_ceiling(packet: BernsteinThresholdPacket) -> Rational:
    constant_root = _exact_square_root(packet.criterion_constant)
    return (
        packet.viscosity**2
        * packet.mesh
        / (2 * packet.criterion_constant * constant_root * packet.comparison_constant)
    )


def _projected_kinetic_rate(packet: LowModeKineticPacket) -> Rational:
    return (
        -packet.projected_enstrophy
        + packet.dissipation * (packet.ray + 3) * packet.nonlinear_flux / (3 * packet.stretching)
        - Fraction(2, 3) * packet.dissipation * packet.ray * packet.projected_kinetic_energy
    )


def _projected_rate_ray_derivative(packet: LowModeKineticPacket) -> Rational:
    return (
        packet.dissipation
        / 3
        * (packet.nonlinear_flux / packet.stretching - 2 * packet.projected_kinetic_energy)
    )


def _dot(left: RationalVector, right: RationalVector) -> Rational:
    return sum(
        (left_value * right_value for left_value, right_value in zip(left, right, strict=True)),
        Fraction(),
    )


def _low_projection(vector: RationalVector) -> RationalVector:
    return vector[0], vector[1], Fraction()


def _base_rotation(vector: RationalVector) -> RationalVector:
    return -vector[1], vector[0], vector[2]


def _field_scale(field: ExactField, scalar: Rational) -> ExactField:
    return {
        mode: crossing.vector_scale(value, crossing.complex_value(scalar))
        for mode, value in field.items()
    }


def _field_add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = crossing.field_add(result, field)
    return result


def _low_stokes_projection(field: ExactField, maximum_eigenvalue: int) -> ExactField:
    return {
        mode: value
        for mode, value in field.items()
        if sum(component**2 for component in mode) <= maximum_eigenvalue
    }


def _kinetic_inner(left: ExactField, right: ExactField) -> Rational:
    value = crossing.field_inner(left, right)
    assert value[1] == 0
    return value[0]


def _dilate_field(field: ExactField, dilation: int) -> ExactField:
    return {
        (
            dilation * mode[0],
            dilation * mode[1],
            dilation * mode[2],
        ): crossing.vector_scale(value, crossing.complex_value(Fraction(1, dilation)))
        for mode, value in field.items()
    }


def _scaled_shape_velocity(field: ExactField, ray: Rational) -> ExactField:
    shape_norm = crossing.enstrophy_inner(field, field)
    nonlinear = crossing.nonlinear(field)
    lambda_field = crossing.lambda_field(field)
    stretching = crossing.enstrophy_inner(field, nonlinear)
    dissipation = crossing.enstrophy_inner(field, lambda_field)
    return _field_add(
        _field_scale(lambda_field, Fraction(-1)),
        _field_scale(
            nonlinear,
            dissipation * (ray + 3) / (3 * stretching),
        ),
        _field_scale(field, -ray * dissipation / (3 * shape_norm)),
    )


def _direct_projected_kinetic_rate(
    field: ExactField, ray: Rational, maximum_eigenvalue: int
) -> Rational:
    shape_norm = crossing.enstrophy_inner(field, field)
    projected_field = _low_stokes_projection(field, maximum_eigenvalue)
    scaled_velocity = _scaled_shape_velocity(field, ray)
    projected_scaled_velocity = _low_stokes_projection(scaled_velocity, maximum_eigenvalue)
    return _kinetic_inner(projected_field, projected_scaled_velocity) / shape_norm


def _projected_kinetic_formula_from_field(
    field: ExactField, ray: Rational, maximum_eigenvalue: int
) -> Rational:
    shape_norm = crossing.enstrophy_inner(field, field)
    nonlinear = crossing.nonlinear(field)
    lambda_field = crossing.lambda_field(field)
    projected_field = _low_stokes_projection(field, maximum_eigenvalue)
    projected_nonlinear = _low_stokes_projection(nonlinear, maximum_eigenvalue)
    stretching = crossing.enstrophy_inner(field, nonlinear)
    normalized_dissipation = crossing.enstrophy_inner(field, lambda_field) / shape_norm
    projected_kinetic_energy = _kinetic_inner(projected_field, projected_field) / (2 * shape_norm)
    projected_enstrophy = crossing.enstrophy_inner(projected_field, projected_field) / shape_norm
    flux_over_stretching = _kinetic_inner(projected_field, projected_nonlinear) / stretching
    return (
        -projected_enstrophy
        + normalized_dissipation * (ray + 3) * flux_over_stretching / 3
        - Fraction(2, 3) * normalized_dissipation * ray * projected_kinetic_energy
    )


def _projected_rate_ray_derivative_from_field(
    field: ExactField, maximum_eigenvalue: int
) -> Rational:
    shape_norm = crossing.enstrophy_inner(field, field)
    nonlinear = crossing.nonlinear(field)
    lambda_field = crossing.lambda_field(field)
    projected_field = _low_stokes_projection(field, maximum_eigenvalue)
    projected_nonlinear = _low_stokes_projection(nonlinear, maximum_eigenvalue)
    normalized_dissipation = crossing.enstrophy_inner(field, lambda_field) / shape_norm
    projected_kinetic_energy = _kinetic_inner(projected_field, projected_field) / (2 * shape_norm)
    flux_over_stretching = _kinetic_inner(
        projected_field, projected_nonlinear
    ) / crossing.enstrophy_inner(field, nonlinear)
    return normalized_dissipation / 3 * (flux_over_stretching - 2 * projected_kinetic_energy)


def _packet(rate_b: Rational, ray: RayCoordinate = Fraction(11, 6)) -> ShapeRatePacket:
    return ShapeRatePacket(
        viscosity=Fraction(1, 100),
        stretching=Fraction(5, 3),
        dissipation=Fraction(7, 4),
        kinetic_energy=Fraction(13, 9),
        rate_b=rate_b,
        rate_c=Fraction(3, 7),
        ray=ray,
        projected_shape_norm=Fraction(9, 10),
        source_norm_factor=Fraction(11, 7),
    )


def test_shape_rate_and_amplitude_inverse_are_exact() -> None:
    packet = NondegenerateShapeRatePacket.model_validate(_packet(Fraction(-2, 5)).model_dump())

    assert _full_shape_rate(packet) == _reduced_shape_rate(packet)
    assert _recovered_amplitude(packet) == _physical_amplitude(packet)
    assert _modal_norm(packet) == _physical_amplitude(packet) * Fraction(9, 10) * Fraction(11, 7)


def test_pydantic_boundary_rejects_degenerate_amplitude_inverse() -> None:
    with pytest.raises(ValidationError, match="nonzero B rate"):
        NondegenerateShapeRatePacket.model_validate(_packet(Fraction()).model_dump())


def test_conditional_zero_b_packets_expose_the_algebraic_blind_locus() -> None:
    packets = tuple(_packet(Fraction(), ray) for ray in (Fraction(-2), Fraction(), Fraction(4)))
    full_rates = {_full_shape_rate(packet) for packet in packets}
    amplitudes = tuple(_physical_amplitude(packet) for packet in packets)

    assert full_rates == {Fraction(3, 4)}
    assert amplitudes[0] < amplitudes[1] < amplitudes[2]
    assert len(set(amplitudes)) == len(amplitudes)


def test_b27_field_bounds_and_quadratic_root_give_exact_envelopes() -> None:
    packet = QuadraticInversePacket(
        kappa=Fraction(2),
        source_bound=Fraction(3),
        covector_remainder=Fraction(1, 4),
        velocity_remainder=Fraction(1, 5),
        beta=Fraction(1, 3),
        cutoff=Fraction(5),
        observation_norm=Fraction(77, 100),
    )

    assert _aggregate_pointwise_bound(packet) == _aligned_scalar_value(packet)
    assert _root_observation_norm(packet) == packet.observation_norm
    assert _root_explicit_envelope(packet) == _aggregate_pointwise_bound(packet)


def test_transported_projector_complement_identity_is_independent() -> None:
    transported_covector = (Fraction(2), Fraction(-1), Fraction(3))
    transported_velocity = (Fraction(5), Fraction(7), Fraction(-2))
    low_covector = _low_projection(transported_covector)
    low_velocity = _low_projection(transported_velocity)
    rotated_low_velocity = _low_projection(_base_rotation(transported_velocity))
    high_covector = tuple(
        value - low for value, low in zip(transported_covector, low_covector, strict=True)
    )
    high_velocity = tuple(
        value - low for value, low in zip(transported_velocity, low_velocity, strict=True)
    )
    projector_defect = tuple(
        value - rotated for value, rotated in zip(low_velocity, rotated_low_velocity, strict=True)
    )

    physical_rate = _dot(transported_covector, transported_velocity)
    aggregate_record = _dot(low_covector, rotated_low_velocity)
    independently_split_error = _dot(high_covector, high_velocity) + _dot(
        low_covector, projector_defect
    )

    assert physical_rate == Fraction(-3)
    assert aggregate_record == Fraction(-19)
    assert independently_split_error == Fraction(16)
    assert physical_rate - aggregate_record == independently_split_error


def test_current_unforced_threshold_reduction_includes_initial_cutoff() -> None:
    passing = CurrentUnforcedThresholdPacket(
        viscosity=Fraction(2),
        first_eigenvalue=Fraction(1, 12),
        criterion_constant=Fraction(4),
        mesh=Fraction(1, 4),
        modal_bound=Fraction(1),
        initial_norm=Fraction(1),
    )
    mesh_failure = passing.model_copy(update={"mesh": Fraction(1)})
    modal_failure = passing.model_copy(update={"modal_bound": Fraction(2)})
    initial_failure = passing.model_copy(update={"initial_norm": Fraction(3)})

    for packet in (passing, mesh_failure, modal_failure, initial_failure):
        assert _current_unforced_threshold(packet) is _reduced_current_unforced_threshold(packet)

    assert _reduced_current_unforced_threshold(passing)
    assert passing.modal_bound**2 == _current_modal_ceiling_squared(passing)
    assert not _reduced_current_unforced_threshold(mesh_failure)
    assert not _reduced_current_unforced_threshold(modal_failure)
    assert not _reduced_current_unforced_threshold(initial_failure)


def test_kinetic_rate_recovers_ray_coordinate_on_conditional_zero_b_locus() -> None:
    packets = tuple(_packet(Fraction(), ray) for ray in (Fraction(-2), Fraction(), Fraction(4)))

    for packet in packets:
        assert _kinetic_recovered_amplitude(packet) == _physical_amplitude(packet)
        assert _kinetic_log_rate(packet) == _kinetic_rate(packet) / packet.kinetic_energy

    interpolation_edge = packets[0].model_copy(update={"kinetic_energy": Fraction(2, 7)})
    assert 2 * interpolation_edge.dissipation * interpolation_edge.kinetic_energy == 1
    assert _amplitude_jacobian_norm_squared(interpolation_edge) == Fraction(1, 9)


def test_dissipation_ceiling_already_bounds_physical_amplitude_by_energy() -> None:
    interpolation_edge = _packet(Fraction()).model_copy(update={"kinetic_energy": Fraction(2, 7)})
    physical_amplitude = _physical_amplitude(interpolation_edge)
    physical_kinetic_energy = physical_amplitude**2 * interpolation_edge.kinetic_energy

    assert 2 * interpolation_edge.dissipation * interpolation_edge.kinetic_energy == 1
    assert physical_amplitude**2 == (2 * interpolation_edge.dissipation * physical_kinetic_energy)


def test_critical_dilation_degrades_kinetic_physical_amplitude_sensitivity() -> None:
    packet = _packet(Fraction())
    dilation = Fraction(3)
    dilated = packet.model_copy(
        update={
            "dissipation": dilation**2 * packet.dissipation,
            "kinetic_energy": packet.kinetic_energy / dilation**2,
        }
    )
    base_sensitivity = 2 * packet.stretching * packet.kinetic_energy / packet.viscosity
    dilated_sensitivity = 2 * dilated.stretching * dilated.kinetic_energy / dilated.viscosity

    assert 2 * dilated.dissipation * dilated.kinetic_energy == (
        2 * packet.dissipation * packet.kinetic_energy
    )
    assert dilated_sensitivity == base_sensitivity / dilation**2


def test_finite_kinetic_projection_recovers_full_law_and_exposes_flux_degeneracy() -> None:
    shape = _packet(Fraction(-2, 5))
    full_projection = LowModeKineticPacket(
        stretching=shape.stretching,
        dissipation=shape.dissipation,
        ray=shape.ray,
        projected_kinetic_energy=shape.kinetic_energy,
        projected_enstrophy=Fraction(1),
        nonlinear_flux=Fraction(),
    )
    degenerate_projection = LowModeKineticPacket(
        stretching=shape.stretching,
        dissipation=shape.dissipation,
        ray=shape.ray,
        projected_kinetic_energy=Fraction(2, 7),
        projected_enstrophy=Fraction(3, 5),
        nonlinear_flux=2 * shape.stretching * Fraction(2, 7),
    )

    assert _projected_kinetic_rate(full_projection) == _kinetic_rate(shape)
    assert _projected_rate_ray_derivative(full_projection) == (
        -Fraction(2, 3) * shape.dissipation * shape.kinetic_energy
    )
    assert _projected_rate_ray_derivative(degenerate_projection) == 0


def test_exact_fourier_projection_replays_flux_tail_and_fixed_cutoff_blindness() -> None:
    field = crossing.build_shape(Fraction(1, 2))
    ray = Fraction(5, 4)
    maximum_eigenvalue = 1
    projected_field = _low_stokes_projection(field, maximum_eigenvalue)
    high_field = _field_add(field, _field_scale(projected_field, Fraction(-1)))
    nonlinear = crossing.nonlinear(field)
    projected_nonlinear = _low_stokes_projection(nonlinear, maximum_eigenvalue)
    shape_norm = crossing.enstrophy_inner(field, field)
    flux = _kinetic_inner(projected_field, projected_nonlinear)

    direct_rate = _direct_projected_kinetic_rate(field, ray, maximum_eigenvalue)
    formula_rate = _projected_kinetic_formula_from_field(field, ray, maximum_eigenvalue)
    direct_ray_increment = (
        _direct_projected_kinetic_rate(field, ray + 1, maximum_eigenvalue) - direct_rate
    )
    formula_ray_derivative = _projected_rate_ray_derivative_from_field(field, maximum_eigenvalue)

    assert crossing.enstrophy_inner(field, nonlinear) == 4
    assert flux != 0
    assert direct_rate == formula_rate
    assert direct_ray_increment == formula_ray_derivative

    kinetic_tail = _kinetic_inner(high_field, high_field) / (2 * shape_norm)
    enstrophy_tail = crossing.enstrophy_inner(high_field, high_field) / shape_norm
    lambda_next = Fraction(2)
    assert kinetic_tail > 0
    assert kinetic_tail == enstrophy_tail / (2 * lambda_next)

    dilation = 2
    dilated = _dilate_field(field, dilation)
    dilated_nonlinear = crossing.nonlinear(dilated)
    assert crossing.enstrophy_inner(dilated, dilated) == shape_norm
    assert crossing.enstrophy_inner(dilated, dilated_nonlinear) == (
        crossing.enstrophy_inner(field, nonlinear)
    )
    assert crossing.enstrophy_inner(
        dilated, crossing.lambda_field(dilated)
    ) == dilation**2 * crossing.enstrophy_inner(field, crossing.lambda_field(field))
    assert not _low_stokes_projection(dilated, maximum_eigenvalue)
    assert not _low_stokes_projection(dilated_nonlinear, maximum_eigenvalue)
    assert _direct_projected_kinetic_rate(dilated, ray, maximum_eigenvalue) == 0
    assert _projected_kinetic_formula_from_field(dilated, ray, maximum_eigenvalue) == 0
    assert _projected_rate_ray_derivative_from_field(dilated, maximum_eigenvalue) == 0


def test_pydantic_boundary_enforces_kinetic_interpolation_inequality() -> None:
    invalid = _packet(Fraction()).model_dump()
    invalid["kinetic_energy"] = Fraction(1, 4)

    with pytest.raises(ValidationError, match="2 D K >= 1"):
        ShapeRatePacket.model_validate(invalid)


def test_bernstein_closure_is_exactly_a_small_data_boundary() -> None:
    boundary = BernsteinThresholdPacket(
        viscosity=Fraction(2),
        criterion_constant=Fraction(4),
        mesh=Fraction(1, 4),
        comparison_constant=Fraction(3, 2),
        energy_bound_squared=Fraction(1, 24),
    )
    current_threshold = CurrentUnforcedThresholdPacket(
        viscosity=boundary.viscosity,
        first_eigenvalue=Fraction(1, 12),
        criterion_constant=boundary.criterion_constant,
        mesh=boundary.mesh,
        modal_bound=Fraction(1),
        initial_norm=Fraction(1),
    )

    assert boundary.energy_bound_squared == _bernstein_small_data_ceiling(boundary)
    assert _bernstein_modal_bound_squared(boundary) == _current_modal_ceiling_squared(
        current_threshold
    )
    assert _bernstein_modal_bound_squared(
        boundary.model_copy(update={"energy_bound_squared": Fraction(1, 12)})
    ) > _current_modal_ceiling_squared(current_threshold)


def test_documentation_declares_the_algebraic_and_source_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    source_index = SOURCE_INDEX_PATH.read_text()

    required_proof_statements = (
        "H_theta=(h,W)_E",
        "=D[C+(2/3)yB]",
        "c_phys=nu D(y+3)/(3S)",
        "Conditional `B=0` amplitude degeneracy",
        "K_theta=-1-(2D/3)yK",
        "||d_y(H_theta,K_theta)||_2",
        "full `Linf V` continuation boundary algebraically",
        "M_h^4<=nu^4/(4 C_BB^3 h^2)",
        "The Bernstein route stops at a small-data boundary",
        "D<=d_0` assumption already closes",
        "finite projection introduces a nonlinear flux",
        "Kinetic-tail control\u201d alone is insufficient",
        "No current B27 theorem supplies",
        "does not solve the Clay",
    )
    assert all(statement in proof for statement in required_proof_statements)
    assert "2603.17322" in source_index
    assert "a1bc852056a73e7a60aed852e75d5aeee22516b35d98c07735c08c7e4a507790" in (source_index)
    assert "2211.15048" in source_index
    assert "b6d55165d1229f4bf7b4dd82015fc71e1817a4db76d2ca4506248a617d179c3c" in (source_index)
