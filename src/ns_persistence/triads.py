from __future__ import annotations

import numpy as np
from pydantic import ConfigDict, validate_call

from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import FourierMode, FourierVelocityField, GridSize, TriadDilation

TRIAD_VALIDATION_CONFIG = ConfigDict(strict=True)
QUADRATIC_SAFETY_FACTOR = 6
MODAL_RATIO = (np.sqrt(17.0) - 1.0) / 8.0
SQRT_TWO = np.sqrt(2.0)


def _mode_index(mode: FourierMode, grid_size: GridSize) -> FourierMode:
    return (
        mode[0] % grid_size,
        mode[1] % grid_size,
        mode[2] % grid_size,
    )


@validate_call(config=TRIAD_VALIDATION_CONFIG)
def normalized_heterochiral_triad_hat(
    config: SpectralRunConfig,
    dilation: TriadDilation = 1,
) -> FourierVelocityField:
    if config.grid_size <= QUADRATIC_SAFETY_FACTOR * dilation:
        raise ValueError("grid size must satisfy N > 6 * dilation")

    operators = SpectralOperators(config)
    normalization = 1.0 / np.sqrt(operators.volume * (2.0 + MODAL_RATIO))
    modal_root = np.sqrt(MODAL_RATIO)
    modes: tuple[FourierMode, ...] = (
        (dilation, 0, 0),
        (0, dilation, 0),
        (-dilation, -dilation, 0),
    )
    coefficients = (
        normalization * np.array([0.0, 1.0, 1j], dtype=np.complex128) / SQRT_TWO,
        normalization * np.array([1.0, 0.0, 1j], dtype=np.complex128) / SQRT_TWO,
        normalization
        * np.array(
            [0.5j * modal_root, -0.5j * modal_root, modal_root / SQRT_TWO],
            dtype=np.complex128,
        ),
    )
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode, coefficient in zip(modes, coefficients, strict=True):
        index = _mode_index(mode, config.grid_size)
        negative_mode = (-mode[0], -mode[1], -mode[2])
        negative_index = _mode_index(negative_mode, config.grid_size)
        velocity_hat[:, index[0], index[1], index[2]] = coefficient
        velocity_hat[
            :,
            negative_index[0],
            negative_index[1],
            negative_index[2],
        ] = np.conjugate(coefficient)
    return velocity_hat
