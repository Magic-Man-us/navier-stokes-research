from __future__ import annotations

from math import fsum, pi

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence import (
    ConnectedModeNetwork,
    HelicalModeSpec,
    ModeNetworkFamily,
    ModeNetworkParameters,
    SpectralOperators,
    SpectralRunConfig,
    minimal_connected_rank_three_family,
    normalized_heterochiral_triad_hat,
    normalized_mode_network_hat,
)
from ns_persistence.lattice import integer_lattice_rank, primitive_integer_normal
from ns_persistence.types import (
    ActiveBandwidth,
    FourierMode,
    FourierSupport,
    FourierTriad,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    HelicitySign,
    ModalEnergyShare,
    ModeNetworkTriads,
)

SIDE_LENGTH = 2.0 * np.pi
VISCOSITY = 0.01
ABSOLUTE_TOLERANCE = 1.0e-12
RELATIVE_TOLERANCE = 1.0e-12
ENERGY_TOLERANCE = 2.0e-14
MINIMAL_TRIADS: ModeNetworkTriads = (
    ((1, 0, 0), (0, 1, 0), (-1, -1, 0)),
    ((1, 0, 0), (0, 0, 1), (-1, 0, -1)),
)
MINIMAL_REPRESENTATIVE_SUPPORT: FourierSupport = (
    (0, 0, 1),
    (0, 1, 0),
    (1, 0, 0),
    (1, 0, 1),
    (1, 1, 0),
)


def run_config(
    grid_size: GridSize,
    active_bandwidth: ActiveBandwidth = 1,
) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=grid_size,
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=0,
        active_bandwidth=active_bandwidth,
        absolute_tolerance=ABSOLUTE_TOLERANCE,
        relative_tolerance=RELATIVE_TOLERANCE,
    )


def network_parameters() -> ModeNetworkParameters:
    return ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.2,
        new_mode_energy_share=0.4,
        relative_phase_radians=0.75,
        vertical_helicity=HelicitySign.POSITIVE,
        oblique_helicity=HelicitySign.NEGATIVE,
    )


def mode_specs(
    support: FourierSupport,
    energy_shares: tuple[ModalEnergyShare, ...],
) -> tuple[HelicalModeSpec, ...]:
    return tuple(
        HelicalModeSpec(
            mode=mode,
            helicity=HelicitySign.POSITIVE,
            phase_radians=0.0,
            energy_share=energy_share,
        )
        for mode, energy_share in zip(support, energy_shares, strict=True)
    )


def uniform_mode_specs(support: FourierSupport) -> tuple[HelicalModeSpec, ...]:
    energy_share = 1.0 / len(support)
    return mode_specs(support, tuple(energy_share for _ in support))


def coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> FourierVelocityCoefficient:
    grid_size = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def test_minimal_family_has_exact_connected_rank_three_contract() -> None:
    parameters = network_parameters()
    family = minimal_connected_rank_three_family(run_config(14), parameters)
    network = family.network
    mode_by_wavevector = {mode.mode: mode for mode in network.modes}

    assert network.triads == MINIMAL_TRIADS
    assert network.representative_support == MINIMAL_REPRESENTATIVE_SUPPORT
    assert network.support_rank == 3
    assert network.connected
    assert primitive_integer_normal(network.representative_support) is None
    assert network.active_bandwidth == 1
    assert len(network.conjugate_support) == 10
    assert all(
        (-mode[0], -mode[1], -mode[2]) in network.conjugate_support
        for mode in network.representative_support
    )
    assert network.genuinely_3d_energy_fraction == pytest.approx(
        parameters.genuinely_3d_energy_fraction
    )
    assert mode_by_wavevector[(1, 0, 0)].helicity is HelicitySign.POSITIVE
    assert mode_by_wavevector[(0, 1, 0)].helicity is HelicitySign.NEGATIVE
    assert mode_by_wavevector[(1, 1, 0)].helicity is HelicitySign.NEGATIVE
    assert mode_by_wavevector[(0, 0, 1)].helicity is parameters.vertical_helicity
    assert mode_by_wavevector[(1, 0, 1)].helicity is parameters.oblique_helicity
    assert mode_by_wavevector[(1, 0, 0)].phase_radians == pytest.approx(1.5 * pi)
    assert mode_by_wavevector[(0, 1, 0)].phase_radians == pytest.approx(0.5 * pi)
    assert mode_by_wavevector[(1, 1, 0)].phase_radians == pytest.approx(0.5 * pi)
    assert mode_by_wavevector[(1, 0, 1)].phase_radians == pytest.approx(
        parameters.relative_phase_radians
    )
    assert fsum(mode.energy_share for mode in network.modes) == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("field_name", "invalid_value", "error_type"),
    (
        ("genuinely_3d_energy_fraction", 0.049, "greater_than_equal"),
        ("new_mode_energy_share", 1.0, "less_than"),
        ("relative_phase_radians", 2.0 * pi, "less_than"),
        ("genuinely_3d_energy_fraction", "0.2", "float_type"),
        ("unexpected_parameter", True, "extra_forbidden"),
    ),
)
def test_parameter_boundary_rejects_invalid_values(
    field_name: str,
    invalid_value: object,
    error_type: str,
) -> None:
    raw_parameters = network_parameters().model_dump()
    raw_parameters[field_name] = invalid_value

    with pytest.raises(ValidationError) as error:
        ModeNetworkParameters.model_validate(raw_parameters)

    assert error.value.errors()[0]["type"] == error_type


@pytest.mark.parametrize("mode", ((0, 0, 0), (-1, 0, 0)))
def test_mode_specs_reject_zero_or_nonrepresentative_modes(mode: FourierMode) -> None:
    with pytest.raises(ValidationError, match="representative"):
        HelicalModeSpec(
            mode=mode,
            helicity=HelicitySign.POSITIVE,
            phase_radians=0.0,
            energy_share=1.0,
        )


def test_network_rejects_nonclosed_triad() -> None:
    malformed_triads: ModeNetworkTriads = (
        ((1, 0, 0), (0, 1, 0), (-1, 0, 0)),
        MINIMAL_TRIADS[1],
    )

    with pytest.raises(ValidationError, match="closed triad"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(MINIMAL_REPRESENTATIVE_SUPPORT),
            triads=malformed_triads,
            active_bandwidth=1,
        )


@pytest.mark.parametrize(
    ("degenerate_triad", "representative_support", "active_bandwidth"),
    (
        (
            ((1, 0, 0), (1, 0, 0), (-2, 0, 0)),
            (*MINIMAL_REPRESENTATIVE_SUPPORT, (2, 0, 0)),
            2,
        ),
        (
            ((1, 0, 0), (2, 0, 0), (-3, 0, 0)),
            (*MINIMAL_REPRESENTATIVE_SUPPORT, (2, 0, 0), (3, 0, 0)),
            3,
        ),
    ),
)
def test_network_rejects_repeated_or_collinear_triad_edges(
    degenerate_triad: FourierTriad,
    representative_support: FourierSupport,
    active_bandwidth: ActiveBandwidth,
) -> None:
    with pytest.raises(ValidationError, match="exact rank two"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(tuple(sorted(representative_support))),
            triads=(*MINIMAL_TRIADS, degenerate_triad),
            active_bandwidth=active_bandwidth,
        )


@pytest.mark.parametrize(
    "duplicate_triad",
    (
        (MINIMAL_TRIADS[0][1], MINIMAL_TRIADS[0][2], MINIMAL_TRIADS[0][0]),
        ((1, 1, 0), (-1, 0, 0), (0, -1, 0)),
    ),
)
def test_network_rejects_permutation_or_global_sign_duplicate_edges(
    duplicate_triad: FourierTriad,
) -> None:
    with pytest.raises(ValidationError, match="unique modulo permutation and global sign"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(MINIMAL_REPRESENTATIVE_SUPPORT),
            triads=(*MINIMAL_TRIADS, duplicate_triad),
            active_bandwidth=1,
        )


def test_network_rejects_zero_mean_violation() -> None:
    zero_mode_triads: ModeNetworkTriads = (
        ((0, 0, 0), (1, 0, 0), (-1, 0, 0)),
        MINIMAL_TRIADS[1],
    )

    with pytest.raises(ValidationError, match="zero-mean"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(MINIMAL_REPRESENTATIVE_SUPPORT),
            triads=zero_mode_triads,
            active_bandwidth=1,
        )


def test_network_rejects_disconnected_triad_graph() -> None:
    disconnected_triads: ModeNetworkTriads = (
        MINIMAL_TRIADS[0],
        ((0, 0, 1), (0, 1, 1), (0, -1, -2)),
    )
    disconnected_support: FourierSupport = (
        (0, 0, 1),
        (0, 1, 0),
        (0, 1, 1),
        (0, 1, 2),
        (1, 0, 0),
        (1, 1, 0),
    )

    with pytest.raises(ValidationError, match="connected"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(disconnected_support),
            triads=disconnected_triads,
            active_bandwidth=2,
        )


def test_connectivity_accounts_for_conjugate_representatives() -> None:
    conjugate_shared_triads: ModeNetworkTriads = (
        MINIMAL_TRIADS[0],
        ((-1, 0, 0), (0, 0, 1), (1, 0, -1)),
    )
    representative_support: FourierSupport = (
        (0, 0, 1),
        (0, 1, 0),
        (1, 0, -1),
        (1, 0, 0),
        (1, 1, 0),
    )

    network = ConnectedModeNetwork(
        modes=uniform_mode_specs(representative_support),
        triads=conjugate_shared_triads,
        active_bandwidth=1,
    )

    assert network.support_rank == 3


def test_network_rejects_rotated_planar_connected_support() -> None:
    rotated_planar_triads: ModeNetworkTriads = (
        ((1, 0, 1), (0, 1, 1), (-1, -1, -2)),
        ((1, 0, 1), (1, 1, 2), (-2, -1, -3)),
    )
    rotated_planar_support: FourierSupport = (
        (0, 1, 1),
        (1, 0, 1),
        (1, 1, 2),
        (2, 1, 3),
    )
    assert all(mode[2] != 0 for mode in rotated_planar_support)
    assert integer_lattice_rank(rotated_planar_support) == 2
    assert primitive_integer_normal(rotated_planar_support) == (1, 1, -1)

    with pytest.raises(ValidationError, match="rank three"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(rotated_planar_support),
            triads=rotated_planar_triads,
            active_bandwidth=3,
        )


def test_network_rejects_incorrect_energy_total_or_vertical_fraction() -> None:
    invalid_total = mode_specs(
        MINIMAL_REPRESENTATIVE_SUPPORT,
        (0.2, 0.2, 0.2, 0.2, 0.3),
    )
    insufficient_vertical_energy = mode_specs(
        MINIMAL_REPRESENTATIVE_SUPPORT,
        (0.02, 0.32, 0.32, 0.02, 0.32),
    )

    with pytest.raises(ValidationError, match="sum to one"):
        ConnectedModeNetwork(
            modes=invalid_total,
            triads=MINIMAL_TRIADS,
            active_bandwidth=1,
        )
    with pytest.raises(ValidationError, match="three-dimensional energy"):
        ConnectedModeNetwork(
            modes=insufficient_vertical_energy,
            triads=MINIMAL_TRIADS,
            active_bandwidth=1,
        )


def test_network_rejects_mode_support_or_bandwidth_mismatch() -> None:
    missing_mode_specs = uniform_mode_specs(MINIMAL_REPRESENTATIVE_SUPPORT[:-1])

    with pytest.raises(ValidationError, match="mode specifications"):
        ConnectedModeNetwork(
            modes=missing_mode_specs,
            triads=MINIMAL_TRIADS,
            active_bandwidth=1,
        )
    with pytest.raises(ValidationError, match="active bandwidth"):
        ConnectedModeNetwork(
            modes=uniform_mode_specs(MINIMAL_REPRESENTATIVE_SUPPORT),
            triads=MINIMAL_TRIADS,
            active_bandwidth=2,
        )


def test_family_boundary_requires_quadratic_resolution_and_matching_bandwidth() -> None:
    parameters = network_parameters()

    with pytest.raises(ValidationError, match="N > 6"):
        minimal_connected_rank_three_family(run_config(6), parameters)
    with pytest.raises(ValidationError, match="active bandwidth"):
        minimal_connected_rank_three_family(run_config(14, active_bandwidth=2), parameters)


@pytest.mark.parametrize("grid_size", (14, 26, 38))
def test_normalized_network_satisfies_direct_spectral_invariants(
    grid_size: GridSize,
) -> None:
    family = minimal_connected_rank_three_family(run_config(grid_size), network_parameters())
    operators = SpectralOperators(family.run)
    velocity_hat = normalized_mode_network_hat(family)
    vorticity_hat = operators.curl_hat(velocity_hat)
    kinetic_energy = 0.5 * operators.energy_inner_product(velocity_hat, velocity_hat)
    divergence = np.sum(operators.wave_numbers * velocity_hat, axis=0)
    active_mode_count = np.count_nonzero(np.linalg.norm(velocity_hat, axis=0))
    direct_3d_energy = 0.0

    assert kinetic_energy == pytest.approx(1.0, rel=ENERGY_TOLERANCE, abs=ENERGY_TOLERANCE)
    assert np.max(np.abs(divergence)) < ABSOLUTE_TOLERANCE
    assert np.max(np.abs(velocity_hat[:, 0, 0, 0])) == 0.0
    assert active_mode_count == 2 * len(family.network.modes)
    for mode_spec in family.network.modes:
        coefficient = coefficient_at_mode(velocity_hat, mode_spec.mode)
        negative_mode = (-mode_spec.mode[0], -mode_spec.mode[1], -mode_spec.mode[2])
        negative_coefficient = coefficient_at_mode(velocity_hat, negative_mode)
        direct_energy_share = operators.volume * float(np.real(np.vdot(coefficient, coefficient)))
        wave_number = 2.0 * np.pi * np.asarray(mode_spec.mode) / family.run.side_length
        helicity_eigenvalue = 1.0 if mode_spec.helicity is HelicitySign.POSITIVE else -1.0

        assert negative_coefficient == pytest.approx(
            np.conjugate(coefficient),
            rel=ENERGY_TOLERANCE,
            abs=ENERGY_TOLERANCE,
        )
        assert direct_energy_share == pytest.approx(
            mode_spec.energy_share,
            rel=ENERGY_TOLERANCE,
            abs=ENERGY_TOLERANCE,
        )
        assert coefficient_at_mode(vorticity_hat, mode_spec.mode) == pytest.approx(
            helicity_eigenvalue * np.linalg.norm(wave_number) * coefficient,
            rel=1.0e-13,
            abs=1.0e-13,
        )
        if mode_spec.mode[2] != 0:
            direct_3d_energy += direct_energy_share

    assert direct_3d_energy == pytest.approx(
        family.network.genuinely_3d_energy_fraction,
        rel=ENERGY_TOLERANCE,
        abs=ENERGY_TOLERANCE,
    )


def test_coefficients_are_resolution_invariant() -> None:
    parameters = network_parameters()
    reference_family = minimal_connected_rank_three_family(run_config(14), parameters)
    reference_hat = normalized_mode_network_hat(reference_family)

    for grid_size in (26, 38):
        refined_family = minimal_connected_rank_three_family(run_config(grid_size), parameters)
        refined_hat = normalized_mode_network_hat(refined_family)
        for mode in reference_family.network.representative_support:
            assert coefficient_at_mode(refined_hat, mode) == pytest.approx(
                coefficient_at_mode(reference_hat, mode),
                rel=ENERGY_TOLERANCE,
                abs=ENERGY_TOLERANCE,
            )


def test_planar_subnetwork_preserves_existing_heterochiral_convention() -> None:
    parameters = network_parameters()
    family = minimal_connected_rank_three_family(run_config(14), parameters)
    network_hat = normalized_mode_network_hat(family)
    triad_hat = normalized_heterochiral_triad_hat(family.run)
    planar_scale = np.sqrt(1.0 - parameters.genuinely_3d_energy_fraction)

    for mode in ((1, 0, 0), (0, 1, 0), (1, 1, 0)):
        assert coefficient_at_mode(network_hat, mode) == pytest.approx(
            planar_scale * coefficient_at_mode(triad_hat, mode),
            rel=1.0e-14,
            abs=1.0e-14,
        )


def test_network_and_family_default_json_round_trip() -> None:
    family = minimal_connected_rank_three_family(run_config(14), network_parameters())

    assert (
        ConnectedModeNetwork.model_validate_json(family.network.model_dump_json())
        == family.network
    )
    assert ModeNetworkFamily.model_validate_json(family.model_dump_json()) == family
