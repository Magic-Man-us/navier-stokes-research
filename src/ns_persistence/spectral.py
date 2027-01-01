from __future__ import annotations

import numpy as np

from ns_persistence.models import SpectralRunConfig
from ns_persistence.types import (
    DealiasMask,
    DivergenceDenominatorNorm,
    DivergenceNumeratorNorm,
    EnergyInnerProduct,
    FourierVelocityField,
    PhysicalVelocityField,
    VelocityShape,
    WaveNumberField,
)

VELOCITY_COMPONENTS = 3
TWO_PI = 2.0 * np.pi


def _cross(
    left: PhysicalVelocityField,
    right: PhysicalVelocityField,
) -> PhysicalVelocityField:
    return np.stack(
        [
            left[1] * right[2] - left[2] * right[1],
            left[2] * right[0] - left[0] * right[2],
            left[0] * right[1] - left[1] * right[0],
        ]
    )


class SpectralOperators:
    def __init__(self, config: SpectralRunConfig) -> None:
        self.config = config
        self.grid_size = config.grid_size
        mode_axis = np.fft.fftfreq(self.grid_size, d=1.0 / self.grid_size)
        mode_components = np.meshgrid(mode_axis, mode_axis, mode_axis, indexing="ij")
        self.mode_numbers: WaveNumberField = np.stack(mode_components)
        self.wave_numbers: WaveNumberField = TWO_PI * self.mode_numbers / config.side_length
        self.wave_number_squared: WaveNumberField = np.sum(self.wave_numbers**2, axis=0)
        self._safe_wave_number_squared = self.wave_number_squared.copy()
        self._safe_wave_number_squared[0, 0, 0] = 1.0
        self.dealias_mask: DealiasMask = np.all(
            np.abs(self.mode_numbers) < self.grid_size / 3.0,
            axis=0,
        )
        self.volume = config.side_length**3

    @property
    def velocity_shape(self) -> VelocityShape:
        return (VELOCITY_COMPONENTS,) + (self.grid_size,) * 3

    def forward(self, velocity: PhysicalVelocityField) -> FourierVelocityField:
        self._validate_shape(velocity)
        transformed = np.fft.fftn(velocity, axes=(-3, -2, -1)) / self.grid_size**3
        return np.asarray(transformed, dtype=np.complex128)

    def inverse_real(self, velocity_hat: FourierVelocityField) -> PhysicalVelocityField:
        self._validate_shape(velocity_hat)
        transformed = np.fft.ifftn(velocity_hat, axes=(-3, -2, -1)) * self.grid_size**3
        imaginary_error = float(np.max(np.abs(transformed.imag)))
        inverse_transform_scale = float(np.max(np.abs(transformed.real)))
        hermitian_tolerance = (
            self.config.absolute_tolerance
            + self.config.relative_tolerance * inverse_transform_scale
        )
        if imaginary_error > hermitian_tolerance:
            raise ValueError("Fourier velocity is not Hermitian within the run tolerance")
        return np.asarray(transformed.real, dtype=np.float64)

    def project(self, velocity_hat: FourierVelocityField) -> FourierVelocityField:
        self._validate_shape(velocity_hat)
        dealiased = velocity_hat * self.dealias_mask
        wave_dot_velocity = np.sum(self.wave_numbers * dealiased, axis=0)
        projected = dealiased - self.wave_numbers * (
            wave_dot_velocity / self._safe_wave_number_squared
        )
        projected[:, 0, 0, 0] = 0.0
        return np.asarray(projected * self.dealias_mask, dtype=np.complex128)

    def curl_hat(self, velocity_hat: FourierVelocityField) -> FourierVelocityField:
        self._validate_shape(velocity_hat)
        wave = self.wave_numbers
        curl = np.stack(
            [
                1j * (wave[1] * velocity_hat[2] - wave[2] * velocity_hat[1]),
                1j * (wave[2] * velocity_hat[0] - wave[0] * velocity_hat[2]),
                1j * (wave[0] * velocity_hat[1] - wave[1] * velocity_hat[0]),
            ]
        )
        return np.asarray(curl, dtype=np.complex128)

    def nonlinear_hat(self, velocity_hat: FourierVelocityField) -> FourierVelocityField:
        velocity_hat = self.project(velocity_hat)
        vorticity_hat = self.curl_hat(velocity_hat)
        velocity = self.inverse_real(velocity_hat)
        vorticity = self.inverse_real(vorticity_hat)
        velocity_cross_vorticity = _cross(velocity, vorticity)
        return self.project(self.forward(velocity_cross_vorticity))

    def linearized_nonlinear_hat(
        self,
        velocity_hat: FourierVelocityField,
        direction_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        projected_velocity = self.project(velocity_hat)
        projected_direction = self.project(direction_hat)
        velocity = self.inverse_real(projected_velocity)
        vorticity = self.inverse_real(self.curl_hat(projected_velocity))
        direction = self.inverse_real(projected_direction)
        direction_vorticity = self.inverse_real(self.curl_hat(projected_direction))
        return self.project(
            self.forward(_cross(direction, vorticity) + _cross(velocity, direction_vorticity))
        )

    def adjoint_linearized_nonlinear_hat(
        self,
        state_hat: FourierVelocityField,
        covector_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        projected_state = self.project(state_hat)
        projected_covector = self.project(covector_hat)
        state = self.inverse_real(projected_state)
        covector = self.inverse_real(projected_covector)
        vorticity = self.inverse_real(self.curl_hat(projected_state))
        vorticity_cross_covector = self.forward(_cross(vorticity, covector))
        covector_cross_state = self.forward(_cross(covector, state))
        return self.project(vorticity_cross_covector + self.curl_hat(covector_cross_state))

    def rhs_hat(self, velocity_hat: FourierVelocityField) -> FourierVelocityField:
        projected = self.project(velocity_hat)
        viscous_term = self.config.viscosity * self.wave_number_squared * projected
        return np.asarray(self.nonlinear_hat(projected) - viscous_term, dtype=np.complex128)

    def linearized_rhs_hat(
        self,
        velocity_hat: FourierVelocityField,
        direction_hat: FourierVelocityField,
    ) -> FourierVelocityField:
        projected_direction = self.project(direction_hat)
        viscous_direction = self.config.viscosity * self.wave_number_squared * projected_direction
        return np.asarray(
            self.linearized_nonlinear_hat(velocity_hat, projected_direction) - viscous_direction,
            dtype=np.complex128,
        )

    def energy_inner_product(
        self,
        left_hat: FourierVelocityField,
        right_hat: FourierVelocityField,
    ) -> EnergyInnerProduct:
        self._validate_shape(left_hat)
        self._validate_shape(right_hat)
        return float(self.volume * np.real(np.vdot(left_hat, right_hat)))

    def registered_divergence_norms(
        self,
        velocity_hat: FourierVelocityField,
    ) -> tuple[DivergenceNumeratorNorm, DivergenceDenominatorNorm]:
        self._validate_shape(velocity_hat)
        divergence_hat = np.sum(self.wave_numbers * velocity_hat, axis=0)
        modal_weighted_velocity = np.sqrt(self.wave_number_squared) * velocity_hat
        return float(np.linalg.norm(divergence_hat)), float(np.linalg.norm(modal_weighted_velocity))

    def _validate_shape(self, velocity: PhysicalVelocityField | FourierVelocityField) -> None:
        if velocity.shape != self.velocity_shape:
            raise ValueError(f"velocity field must have shape {self.velocity_shape}")
