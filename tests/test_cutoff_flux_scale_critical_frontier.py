from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ns_persistence.certification.intervals import (
    add_intervals,
    complex_conjugate,
    point_interval,
    vector_real_inner_product,
)
from ns_persistence.sparse_diagnostics import homogeneous_sobolev_squared, sparse_rhs
from ns_persistence.types import (
    ExactComplexInterval,
    ExactSparseFourierField,
    ExactVectorInterval,
    FourierMode,
    RationalIntervalBounds,
)

type Rational = Fraction
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type UnitOrLargerRational = Annotated[Fraction, Field(ge=1)]
type DilationFactor = Annotated[int, Field(ge=1)]
type TriadIndex = Annotated[int, Field(ge=2)]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "cutoff-flux-scale-critical-frontier.md"
)


class FluxTailPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff: PositiveRational
    tail_enstrophy: NonnegativeRational
    flux_constant: PositiveRational
    flux_magnitude: NonnegativeRational

    @model_validator(mode="after")
    def satisfies_unit_enstrophy_and_flux_bound(self) -> Self:
        if self.tail_enstrophy > 1:
            raise ValueError("the high-frequency enstrophy tail cannot exceed one")
        if self.flux_magnitude**2 > _universal_flux_bound_squared(self):
            raise ValueError("the flux exceeds the universal tail estimate")
        return self


class ModalBernsteinPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff: PositiveRational
    kinetic_norm_squared: PositiveRational


class EnergyRedundancyPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    initial_kinetic_energy: PositiveRational
    dissipation_ceiling: PositiveRational


class StretchingRatioPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    initial_kinetic_energy: PositiveRational
    stretching_constant: PositiveRational
    dissipation_stretching_ratio: PositiveRational


class CoveringDilationPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    dilation: DilationFactor
    minimum_base_wavenumber: PositiveRational
    cutoff: PositiveRational
    base_kinetic_energy: PositiveRational
    base_dissipation: PositiveRational
    base_stretching: PositiveRational

    @model_validator(mode="after")
    def lies_strictly_above_the_fixed_cutoff(self) -> Self:
        if self.dilation * self.minimum_base_wavenumber <= self.cutoff:
            raise ValueError("the dilated support must lie strictly above the cutoff")
        return self


class CriticalKineticPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    dissipation_fourth_root: PositiveRational
    critical_stretching_efficiency: PositiveRational
    kinetic_energy: PositiveRational
    ray: Annotated[Fraction, Field(gt=-3)]

    @model_validator(mode="after")
    def satisfies_fourier_interpolation(self) -> Self:
        if 2 * _dissipation(self) * self.kinetic_energy < 1:
            raise ValueError("unit-enstrophy shapes require 2 D K >= 1")
        return self


class AdaptiveCutoffPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    dissipation_fourth_root: PositiveRational
    eta_square_root: UnitOrLargerRational
    stretching_efficiency_floor: PositiveRational
    flux_constant: PositiveRational
    agmon_constant: PositiveRational
    fourier_counting_constant: PositiveRational
    sobolev_constant_square_root: PositiveRational
    centered_scaled_rate_bound: NonnegativeRational

    @model_validator(mode="after")
    def has_positive_adaptive_gap(self) -> Self:
        if _adaptive_refined_gap(self) <= 0:
            raise ValueError("the adaptive cutoff must leave a positive kinetic gap")
        return self


def _universal_flux_bound_squared(packet: FluxTailPacket) -> Rational:
    return packet.flux_constant**2 * packet.tail_enstrophy / packet.cutoff


def _point_complex(real: Rational, imaginary: Rational = Fraction()) -> ExactComplexInterval:
    return point_interval(real), point_interval(imaginary)


def _point_vector(
    first: ExactComplexInterval,
    second: ExactComplexInterval,
    third: ExactComplexInterval,
) -> ExactVectorInterval:
    return first, second, third


def _negate_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _conjugate_vector(vector: ExactVectorInterval) -> ExactVectorInterval:
    return (
        complex_conjugate(vector[0]),
        complex_conjugate(vector[1]),
        complex_conjugate(vector[2]),
    )


def _exact_triad_field(index: TriadIndex) -> ExactSparseFourierField:
    n = Fraction(index)
    zero = _point_complex(Fraction())
    p: FourierMode = (0, 1, 0)
    k: FourierMode = (index, 0, 0)
    r: FourierMode = (index, -1, 0)
    positive: ExactSparseFourierField = {
        p: _point_vector(_point_complex(Fraction(1)), zero, zero),
        k: _point_vector(zero, _point_complex(Fraction(), 1 / n**2), zero),
        r: _point_vector(_point_complex(1 / n**3), _point_complex(1 / n**2), zero),
    }
    return positive | {
        _negate_mode(mode): _conjugate_vector(coefficient) for mode, coefficient in positive.items()
    }


def _exact_interval_value(interval: RationalIntervalBounds) -> Rational:
    assert interval[0] == interval[1]
    return interval[0]


def _repository_triad_invariants(
    index: TriadIndex,
) -> tuple[Rational, Rational, Rational, tuple[FourierMode, ...]]:
    field = _exact_triad_field(index)
    nonlinear = sparse_rhs(
        field,
        inverse_sqrt_volume=point_interval(Fraction(1)),
        viscosity=Fraction(),
    ).field
    retained_modes = tuple(
        sorted(mode for mode in field if sum(component**2 for component in mode) <= index**2)
    )
    flux = point_interval(Fraction())
    for mode in retained_modes:
        flux = add_intervals(
            flux,
            vector_real_inner_product(field[mode], nonlinear[mode]),
        )
    return (
        _exact_interval_value(homogeneous_sobolev_squared(field, 1)),
        _exact_interval_value(homogeneous_sobolev_squared(field, 2)),
        _exact_interval_value(flux),
        retained_modes,
    )


def _raw_triad_enstrophy_squared(index: TriadIndex) -> Rational:
    n = Fraction(index)
    return 2 * (1 + 1 / n**2 + (n**2 + 1) ** 2 / n**6)


def _raw_triad_dissipation(index: TriadIndex) -> Rational:
    n = Fraction(index)
    return 2 * (2 + (n**2 + 1) ** 3 / n**6)


def _raw_triad_flux_magnitude(index: TriadIndex) -> Rational:
    n = Fraction(index)
    return 2 * (n**2 - 1) / n**5


def _raw_triad_energy_transfers(
    index: TriadIndex,
) -> tuple[Rational, Rational, Rational]:
    n = Fraction(index)
    common = 2 / n**5
    return common, -(n**2) * common, (n**2 - 1) * common


def _normalized_triad_dissipation(index: TriadIndex) -> Rational:
    return _raw_triad_dissipation(index) / _raw_triad_enstrophy_squared(index)


def _scaled_normalized_triad_flux_squared(index: TriadIndex) -> Rational:
    n = Fraction(index)
    normalization = _raw_triad_enstrophy_squared(index)
    return n**6 * _raw_triad_flux_magnitude(index) ** 2 / normalization**3


def _single_shell_modal_enstrophy(packet: ModalBernsteinPacket) -> Rational:
    return packet.cutoff**2 * packet.kinetic_norm_squared


def _d_ceiling_amplitude_squared(packet: EnergyRedundancyPacket) -> Rational:
    return 2 * packet.dissipation_ceiling * packet.initial_kinetic_energy


def _ratio_implied_d_ceiling(packet: StretchingRatioPacket) -> Rational:
    return (packet.stretching_constant * packet.dissipation_stretching_ratio) ** 4


def _ratio_implied_amplitude_squared(packet: StretchingRatioPacket) -> Rational:
    return 2 * packet.initial_kinetic_energy * _ratio_implied_d_ceiling(packet)


def _dilated_kinetic_energy(packet: CoveringDilationPacket) -> Rational:
    return packet.base_kinetic_energy / packet.dilation**2


def _dilated_dissipation(packet: CoveringDilationPacket) -> Rational:
    return packet.base_dissipation * packet.dilation**2


def _dissipation(packet: CriticalKineticPacket) -> Rational:
    return packet.dissipation_fourth_root**4


def _stretching(packet: CriticalKineticPacket) -> Rational:
    return packet.critical_stretching_efficiency * packet.dissipation_fourth_root**3


def _kinetic_rate(packet: CriticalKineticPacket) -> Rational:
    return -1 - Fraction(2, 3) * _dissipation(packet) * packet.ray * packet.kinetic_energy


def _critical_rate_defect(packet: CriticalKineticPacket) -> Rational:
    bracket = 1 - (_kinetic_rate(packet) + 1) / (2 * _dissipation(packet) * packet.kinetic_energy)
    return packet.dissipation_fourth_root * bracket


def _critical_amplitude(packet: CriticalKineticPacket) -> Rational:
    return packet.viscosity * _critical_rate_defect(packet) / packet.critical_stretching_efficiency


def _adaptive_cutoff(packet: AdaptiveCutoffPacket) -> Rational:
    return packet.eta_square_root**2 * packet.dissipation_fourth_root**2


def _adaptive_gap(packet: AdaptiveCutoffPacket) -> Rational:
    return (
        1
        - 1 / packet.eta_square_root**4
        - packet.flux_constant / (packet.stretching_efficiency_floor * packet.eta_square_root)
    )


def _adaptive_refined_gap(packet: AdaptiveCutoffPacket) -> Rational:
    eta_root = packet.eta_square_root
    high_frequency_error = (
        2 * packet.agmon_constant / eta_root**6
        + 4
        * (packet.fourier_counting_constant + packet.sobolev_constant_square_root**3)
        / eta_root**7
    ) / packet.stretching_efficiency_floor
    return 1 - 1 / eta_root**4 - high_frequency_error


def _adaptive_delta_lower(packet: AdaptiveCutoffPacket) -> Rational:
    dissipation = packet.dissipation_fourth_root**4
    return _adaptive_refined_gap(packet) / dissipation


def _adaptive_amplitude_upper(packet: AdaptiveCutoffPacket) -> Rational:
    return (
        packet.viscosity
        * packet.centered_scaled_rate_bound
        / (packet.stretching_efficiency_floor * _adaptive_refined_gap(packet))
    )


def _boundary_centered_rate(packet: AdaptiveCutoffPacket, ray_shift: PositiveRational) -> Rational:
    return ray_shift * _adaptive_refined_gap(packet) / 3


def _centered_rate_amplitude(
    packet: AdaptiveCutoffPacket,
    centered_rate: NonnegativeRational,
) -> Rational:
    critical_defect = packet.dissipation_fourth_root * centered_rate / _adaptive_refined_gap(packet)
    return packet.viscosity * critical_defect / packet.stretching_efficiency_floor


def test_universal_flux_tail_estimate_is_exactly_q_to_minus_one_half() -> None:
    boundary = FluxTailPacket(
        cutoff=Fraction(25),
        tail_enstrophy=Fraction(9, 16),
        flux_constant=Fraction(2),
        flux_magnitude=Fraction(3, 10),
    )

    assert boundary.flux_magnitude**2 == _universal_flux_bound_squared(boundary)
    assert (
        _universal_flux_bound_squared(boundary.model_copy(update={"cutoff": Fraction(100)}))
        == boundary.flux_magnitude**2 / 4
    )

    with pytest.raises(ValidationError, match="flux exceeds"):
        FluxTailPacket.model_validate(boundary.model_dump() | {"flux_magnitude": Fraction(31, 100)})


def test_exact_sharp_projector_family_has_bounded_d_and_q_cubed_flux() -> None:
    indices: tuple[TriadIndex, ...] = (2, 3, 5, 11, 20, 100)
    dissipation_values = tuple(_normalized_triad_dissipation(index) for index in indices)
    scaled_flux_values = tuple(_scaled_normalized_triad_flux_squared(index) for index in indices)

    assert all(value < 3 for value in dissipation_values)
    assert dissipation_values == tuple(sorted(dissipation_values))
    assert scaled_flux_values == tuple(sorted(scaled_flux_values))
    assert scaled_flux_values[-1] < Fraction(1, 2)
    assert Fraction(49, 100) < scaled_flux_values[-1]

    for index in indices:
        low_transfer, retained_high_transfer, excluded_transfer = _raw_triad_energy_transfers(index)
        n = Fraction(index)
        assert low_transfer + retained_high_transfer + excluded_transfer == 0
        assert low_transfer + n**2 * retained_high_transfer + (n**2 + 1) * excluded_transfer == 0
        assert low_transfer + retained_high_transfer == -_raw_triad_flux_magnitude(index)

    for index in (2, 3, 5, 11):
        raw_enstrophy, raw_dissipation, raw_flux, retained_modes = _repository_triad_invariants(
            index
        )
        expected_retained = tuple(sorted(((0, -1, 0), (0, 1, 0), (-index, 0, 0), (index, 0, 0))))
        assert raw_enstrophy == _raw_triad_enstrophy_squared(index)
        assert raw_dissipation == _raw_triad_dissipation(index)
        assert raw_flux == -_raw_triad_flux_magnitude(index)
        assert retained_modes == expected_retained


def test_single_shell_saturates_the_q_squared_bernstein_scaling() -> None:
    packet = ModalBernsteinPacket(
        cutoff=Fraction(7),
        kinetic_norm_squared=Fraction(5, 3),
    )
    doubled = packet.model_copy(update={"cutoff": 2 * packet.cutoff})

    assert _single_shell_modal_enstrophy(doubled) == 4 * _single_shell_modal_enstrophy(packet)
    assert _single_shell_modal_enstrophy(packet) / packet.cutoff == Fraction(35, 3)


def test_d_ceiling_already_bounds_physical_amplitude_from_energy() -> None:
    packet = EnergyRedundancyPacket(
        initial_kinetic_energy=Fraction(7, 5),
        dissipation_ceiling=Fraction(11, 3),
    )
    amplitude_squared = _d_ceiling_amplitude_squared(packet)
    interpolation_edge_kinetic = 1 / (2 * packet.dissipation_ceiling)

    assert amplitude_squared * interpolation_edge_kinetic == packet.initial_kinetic_energy


def test_d_over_s_ceiling_implies_a_d_ceiling_before_any_rate_observation() -> None:
    packet = StretchingRatioPacket(
        initial_kinetic_energy=Fraction(7, 5),
        stretching_constant=Fraction(3, 2),
        dissipation_stretching_ratio=Fraction(4, 3),
    )

    assert _ratio_implied_d_ceiling(packet) == 16
    assert _ratio_implied_amplitude_squared(packet) == Fraction(224, 5)


def test_covering_dilation_is_exactly_blind_above_a_fixed_cutoff() -> None:
    packet = CoveringDilationPacket(
        dilation=5,
        minimum_base_wavenumber=Fraction(2),
        cutoff=Fraction(9),
        base_kinetic_energy=Fraction(7, 4),
        base_dissipation=Fraction(13, 3),
        base_stretching=Fraction(5, 7),
    )

    assert _dilated_kinetic_energy(packet) == Fraction(7, 100)
    assert _dilated_dissipation(packet) == Fraction(325, 3)
    assert packet.base_stretching == Fraction(5, 7)

    with pytest.raises(ValidationError, match="strictly above"):
        CoveringDilationPacket.model_validate(packet.model_dump() | {"cutoff": Fraction(10)})


def test_scale_critical_rate_defect_recovers_amplitude_without_a_d_ceiling() -> None:
    packet = CriticalKineticPacket(
        viscosity=Fraction(1, 10),
        dissipation_fourth_root=Fraction(2),
        critical_stretching_efficiency=Fraction(3, 5),
        kinetic_energy=Fraction(1, 32),
        ray=Fraction(3),
    )

    assert 2 * _dissipation(packet) * packet.kinetic_energy == 1
    assert _kinetic_rate(packet) == -2
    assert _critical_rate_defect(packet) == 4
    assert _stretching(packet) == Fraction(24, 5)
    assert _critical_amplitude(packet) == Fraction(2, 3)


def test_adaptive_cutoff_has_a_scale_uniform_gap_and_centered_rate_bound() -> None:
    packet = AdaptiveCutoffPacket(
        viscosity=Fraction(1, 10),
        dissipation_fourth_root=Fraction(3),
        eta_square_root=Fraction(4),
        stretching_efficiency_floor=Fraction(1),
        flux_constant=Fraction(1),
        agmon_constant=Fraction(1),
        fourier_counting_constant=Fraction(1),
        sobolev_constant_square_root=Fraction(1),
        centered_scaled_rate_bound=Fraction(5, 2),
    )

    assert _adaptive_cutoff(packet) == 144
    assert _adaptive_gap(packet) == Fraction(191, 256)
    assert _adaptive_refined_gap(packet) == Fraction(1019, 1024)
    assert _adaptive_delta_lower(packet) == Fraction(1019, 82944)
    assert _adaptive_amplitude_upper(packet) == Fraction(256, 1019)

    boundary_ray_shift = (
        3
        * packet.centered_scaled_rate_bound
        / (packet.dissipation_fourth_root * _adaptive_refined_gap(packet))
    )
    centered_rate = _boundary_centered_rate(packet, boundary_ray_shift)
    assert packet.dissipation_fourth_root * centered_rate == packet.centered_scaled_rate_bound
    assert _centered_rate_amplitude(packet, centered_rate) == _adaptive_amplitude_upper(packet)

    with pytest.raises(ValidationError, match="positive kinetic gap"):
        AdaptiveCutoffPacket.model_validate(packet.model_dump() | {"eta_square_root": Fraction(1)})


def test_proof_records_exact_theorems_and_proposed_boundary_separately() -> None:
    proof = PROOF_PATH.read_text()

    exact_statements = (
        "|Phi_q|<=C_Phi q^(-1/2) e_>q^(1/2)",
        "D<=C_T^4 rho_0^4",
        "Gamma_q:=D delta_q>=gamma_eta",
        "No uniform pointwise amplitude-recovery theorem",
        "with that projector held fixed",
        "smallest admissible spectral cutoff",
        "partial_qP_q q_theta",
        "its Galerkin values need not",
    )
    proposed_statements = (
        "Proposed, not sealed",
        "Euclidean localization",
    )

    assert all(statement in proof for statement in exact_statements)
    assert all(statement in proof for statement in proposed_statements)
