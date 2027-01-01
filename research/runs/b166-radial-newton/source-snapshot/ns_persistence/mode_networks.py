from __future__ import annotations

from math import pi

import numpy as np

from ns_persistence.models import (
    ConnectedModeNetwork,
    HelicalModeSpec,
    ModeNetworkFamily,
    ModeNetworkParameters,
    SpectralRunConfig,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    ActiveBandwidth,
    FourierMode,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    HelicityEigenvalue,
    HelicitySign,
    ModalEnergyShare,
    ModeNetworkTriads,
    PhaseRadians,
)

MINIMAL_NETWORK_BANDWIDTH: ActiveBandwidth = 1
MINIMAL_NETWORK_TRIADS: ModeNetworkTriads = (
    ((1, 0, 0), (0, 1, 0), (-1, -1, 0)),
    ((1, 0, 0), (0, 0, 1), (-1, 0, -1)),
)
MODAL_RATIO = (np.sqrt(17.0) - 1.0) / 8.0
SQRT_TWO = np.sqrt(2.0)


def _mode_index(mode: FourierMode, grid_size: GridSize) -> FourierMode:
    return (
        mode[0] % grid_size,
        mode[1] % grid_size,
        mode[2] % grid_size,
    )


def _helicity_eigenvalue(helicity: HelicitySign) -> HelicityEigenvalue:
    return 1 if helicity is HelicitySign.POSITIVE else -1


def _helical_basis(
    mode: FourierMode,
    helicity: HelicitySign,
) -> FourierVelocityCoefficient:
    unit_mode = np.asarray(mode, dtype=np.float64)
    unit_mode /= np.linalg.norm(unit_mode)
    reference_axis = np.zeros(3, dtype=np.float64)
    reference_axis[int(np.argmin(np.abs(unit_mode)))] = 1.0
    tangent = np.cross(reference_axis, unit_mode)
    tangent /= np.linalg.norm(tangent)
    binormal = np.cross(unit_mode, tangent)
    basis = (
        tangent + 1j * _helicity_eigenvalue(helicity) * binormal
    ) / SQRT_TWO
    return np.asarray(basis, dtype=np.complex128)


def _mode_spec(
    mode: FourierMode,
    helicity: HelicitySign,
    phase_radians: PhaseRadians,
    energy_share: ModalEnergyShare,
) -> HelicalModeSpec:
    return HelicalModeSpec(
        mode=mode,
        helicity=helicity,
        phase_radians=phase_radians,
        energy_share=energy_share,
    )


def minimal_connected_rank_three_family(
    config: SpectralRunConfig,
    parameters: ModeNetworkParameters,
) -> ModeNetworkFamily:
    planar_energy_fraction = 1.0 - parameters.genuinely_3d_energy_fraction
    planar_mode_energy_share = planar_energy_fraction / (2.0 + MODAL_RATIO)
    planar_oblique_energy_share = MODAL_RATIO * planar_mode_energy_share
    vertical_energy_share = (
        parameters.genuinely_3d_energy_fraction * parameters.new_mode_energy_share
    )
    oblique_energy_share = (
        parameters.genuinely_3d_energy_fraction - vertical_energy_share
    )
    network = ConnectedModeNetwork(
        modes=(
            _mode_spec(
                (0, 0, 1),
                parameters.vertical_helicity,
                0.0,
                vertical_energy_share,
            ),
            _mode_spec(
                (0, 1, 0),
                HelicitySign.NEGATIVE,
                0.5 * pi,
                planar_mode_energy_share,
            ),
            _mode_spec(
                (1, 0, 0),
                HelicitySign.POSITIVE,
                1.5 * pi,
                planar_mode_energy_share,
            ),
            _mode_spec(
                (1, 0, 1),
                parameters.oblique_helicity,
                parameters.relative_phase_radians,
                oblique_energy_share,
            ),
            _mode_spec(
                (1, 1, 0),
                HelicitySign.NEGATIVE,
                0.5 * pi,
                planar_oblique_energy_share,
            ),
        ),
        triads=MINIMAL_NETWORK_TRIADS,
        active_bandwidth=MINIMAL_NETWORK_BANDWIDTH,
    )
    return ModeNetworkFamily(run=config, network=network)


def normalized_mode_network_hat(family: ModeNetworkFamily) -> FourierVelocityField:
    operators = SpectralOperators(family.run)
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode_spec in family.network.modes:
        phase = np.exp(1j * mode_spec.phase_radians)
        amplitude = np.sqrt(mode_spec.energy_share / operators.volume)
        coefficient = amplitude * phase * _helical_basis(
            mode_spec.mode,
            mode_spec.helicity,
        )
        index = _mode_index(mode_spec.mode, family.run.grid_size)
        negative_mode = (-mode_spec.mode[0], -mode_spec.mode[1], -mode_spec.mode[2])
        negative_index = _mode_index(negative_mode, family.run.grid_size)
        velocity_hat[:, index[0], index[1], index[2]] = coefficient
        velocity_hat[
            :,
            negative_index[0],
            negative_index[1],
            negative_index[2],
        ] = np.conjugate(coefficient)
    return velocity_hat
