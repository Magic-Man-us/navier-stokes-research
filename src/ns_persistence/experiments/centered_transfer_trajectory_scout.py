from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import centered_transfer_localization_scout as b192
from ns_persistence.experiments.genuine_3d_accumulated_action_search import _phi_arrays
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import GridSize, RandomSeed

type ComplexArray = npt.NDArray[np.complex128]

DEFAULT_SEED: RandomSeed = 196_000
DEFAULT_GRID_SIZE: GridSize = 48
DEFAULT_LOCALIZATION = 1.5
DEFAULT_HORIZON = 5.0e-4
DEFAULT_COARSE_STEP = 5.0e-6
DEFAULT_FINE_STEP = 2.5e-6
DEFAULT_CFL_NUMBER = 0.2
DEFAULT_VISCOSITY = 1.0
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
TEMPORAL_AGREEMENT_TOLERANCE = 1.0e-2

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
DecisionFlag = Annotated[bool, Strict()]


class _B196Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B196PilotConfig(_B196Model):
    seed: RandomSeed = DEFAULT_SEED
    grid_size: Literal[48] = 48
    localization: PositiveScalar = DEFAULT_LOCALIZATION
    horizon: PositiveScalar = DEFAULT_HORIZON
    coarse_step_size: PositiveScalar = DEFAULT_COARSE_STEP
    fine_step_size: PositiveScalar = DEFAULT_FINE_STEP
    cfl_number: PositiveScalar = DEFAULT_CFL_NUMBER
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE

    @model_validator(mode="after")
    def fixed_b182_normalization_and_nested_steps(self) -> Self:
        if self.grid_size != DEFAULT_GRID_SIZE:
            raise ValueError("B196 is fixed to the staged N=48 ladder")
        if self.localization != DEFAULT_LOCALIZATION:
            raise ValueError("B196 is fixed to the B192 lambda-1.5 packet")
        if self.viscosity != DEFAULT_VISCOSITY:
            raise ValueError("B196 is fixed to the B182 unit-viscosity normalization")
        if self.side_length != DEFAULT_SIDE_LENGTH:
            raise ValueError("B196 is fixed to the B182 side-length-2pi normalization")
        if self.coarse_step_size != 2.0 * self.fine_step_size:
            raise ValueError("B196 requires the exact two-to-one timestep refinement")
        coarse_steps = self.horizon / self.coarse_step_size
        fine_steps = self.horizon / self.fine_step_size
        if not coarse_steps.is_integer() or not fine_steps.is_integer():
            raise ValueError("B196 horizon must be an integral count of both timesteps")
        return self


class FieldAudit(_B196Model):
    hermitian_error: NonnegativeScalar
    divergence_error: NonnegativeScalar
    zero_mode_error: NonnegativeScalar
    strict_mask_error: NonnegativeScalar


class B196Sample(_B196Model):
    time: NonnegativeScalar
    kinetic_energy: PositiveScalar
    enstrophy: PositiveScalar
    dissipation: PositiveScalar
    x: PositiveScalar
    centered_variance: PositiveScalar
    centered_transfer: FiniteScalar
    r_flux: FiniteScalar
    excess_c_minus_2nu_v: FiniteScalar
    trapezoidal_excess_integral: FiniteScalar
    edge_enstrophy_fraction: NonnegativeScalar
    cfl_step_cap: PositiveScalar

    @model_validator(mode="after")
    def state_scalars_are_finite(self) -> Self:
        if self.x != self.dissipation / (2.0 * self.enstrophy):
            raise ValueError("trajectory x diagnostic drifted")
        if self.r_flux != self.centered_transfer / self.centered_variance:
            raise ValueError("trajectory flux ratio drifted")
        if self.excess_c_minus_2nu_v != self.centered_transfer - 2.0 * self.centered_variance:
            raise ValueError("trajectory excess diagnostic drifted")
        if self.edge_enstrophy_fraction > 1.0:
            raise ValueError("edge enstrophy fraction cannot exceed one")
        return self


class B196Run(_B196Model):
    label: Literal["coarse", "fine"]
    step_size: PositiveScalar
    step_count: Annotated[int, Strict(), Field(gt=0)]
    final_time: PositiveScalar
    ray_optimal_amplitude: PositiveScalar
    initial_audit: FieldAudit
    maximum_audit: FieldAudit
    samples: tuple[B196Sample, ...]
    minimum_cfl_step_cap: PositiveScalar
    maximum_edge_enstrophy_fraction: NonnegativeScalar
    exact_log_x_change: FiniteScalar
    trapezoidal_identity_residual: FiniteScalar
    completed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_run_schedule_and_aggregates(self) -> Self:
        if self.final_time != self.step_size * self.step_count:
            raise ValueError("run final time drifted")
        if len(self.samples) != self.step_count + 1:
            raise ValueError("run sample count drifted")
        if tuple(sample.time for sample in self.samples) != tuple(
            index * self.step_size for index in range(self.step_count + 1)
        ):
            raise ValueError("run time grid drifted")
        accumulated_excess = 0.0
        if self.samples[0].trapezoidal_excess_integral != accumulated_excess:
            raise ValueError("initial trapezoidal excess integral drifted")
        for index in range(1, len(self.samples)):
            previous = self.samples[index - 1]
            current = self.samples[index]
            accumulated_excess += (
                0.5
                * (current.time - previous.time)
                * (previous.excess_c_minus_2nu_v + current.excess_c_minus_2nu_v)
            )
            if current.trapezoidal_excess_integral != accumulated_excess:
                raise ValueError("cumulative trapezoidal excess integral drifted")
        exact_log_x_change = math.log(self.samples[-1].x / self.samples[0].x)
        if self.exact_log_x_change != exact_log_x_change:
            raise ValueError("exact log-x change drifted")
        residual = exact_log_x_change - accumulated_excess
        if self.trapezoidal_identity_residual != residual:
            raise ValueError("trapezoidal identity residual drifted")
        if self.minimum_cfl_step_cap != min(sample.cfl_step_cap for sample in self.samples):
            raise ValueError("minimum CFL cap drifted")
        if self.maximum_edge_enstrophy_fraction != max(
            sample.edge_enstrophy_fraction for sample in self.samples
        ):
            raise ValueError("edge enstrophy aggregate drifted")
        if self.maximum_audit.hermitian_error > 1.0e-10:
            raise ValueError("trajectory Hermitian error drifted")
        if self.maximum_audit.divergence_error > 1.0e-10:
            raise ValueError("trajectory divergence error drifted")
        if self.maximum_audit.zero_mode_error != 0.0 or self.maximum_audit.strict_mask_error != 0.0:
            raise ValueError("trajectory strict-dealiasing audit drifted")
        return self


class B196TemporalComparison(_B196Model):
    final_r_flux_relative_difference: NonnegativeScalar
    final_excess_relative_difference: NonnegativeScalar
    final_integral_relative_difference: NonnegativeScalar
    final_enstrophy_relative_difference: NonnegativeScalar
    final_x_relative_difference: NonnegativeScalar
    coarse_absolute_identity_residual: PositiveScalar
    fine_absolute_identity_residual: NonnegativeScalar
    identity_residual_reduction_ratio: NonnegativeScalar
    identity_residual_reduces: Literal[True]
    temporal_agreement: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_temporal_agreement(self) -> Self:
        if self.identity_residual_reduction_ratio != (
            self.fine_absolute_identity_residual / self.coarse_absolute_identity_residual
        ):
            raise ValueError("identity residual reduction ratio drifted")
        if self.fine_absolute_identity_residual >= self.coarse_absolute_identity_residual:
            raise ValueError("identity residual did not strictly reduce")
        errors = (
            self.final_r_flux_relative_difference,
            self.final_excess_relative_difference,
            self.final_integral_relative_difference,
            self.final_enstrophy_relative_difference,
            self.final_x_relative_difference,
        )
        if self.temporal_agreement != all(
            error <= TEMPORAL_AGREEMENT_TOLERANCE for error in errors
        ):
            raise ValueError("temporal agreement flag drifted")
        return self


class B196SpatialGate(_B196Model):
    n64_attempted: Literal[False]
    reason: Literal["absent_bounded_scout_prioritizes_completed_N48_timestep_refinement"]


class B196TruthBoundary(_B196Model):
    numerical_reconnaissance_only: Literal[True]
    strict_dealiasing_checked: Literal[True]
    bounded_n48_timestep_refinement_completed: Literal[True]
    n64_spatial_refinement_completed: Literal[False]
    trajectory_limit_proved: Literal[False]
    periodic_limit_proved: Literal[False]
    flux_inequality_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B196PilotReport(_B196Model):
    schema_version: Literal["b196-centered-transfer-trajectory-scout-v2"]
    config: B196PilotConfig
    coarse: B196Run
    fine: B196Run
    temporal_comparison: B196TemporalComparison
    spatial_gate: B196SpatialGate
    truth: B196TruthBoundary

    @model_validator(mode="after")
    def reconstructs_cross_run_contract(self) -> Self:
        if self.coarse.label != "coarse" or self.fine.label != "fine":
            raise ValueError("trajectory refinement labels drifted")
        if self.coarse.step_size != self.config.coarse_step_size:
            raise ValueError("coarse step size drifted")
        if self.fine.step_size != self.config.fine_step_size:
            raise ValueError("fine step size drifted")
        if (
            self.coarse.final_time != self.config.horizon
            or self.fine.final_time != self.config.horizon
        ):
            raise ValueError("trajectory horizon drifted")
        comparison = _comparison(self.coarse, self.fine)
        if self.temporal_comparison != comparison:
            raise ValueError("temporal comparison drifted")
        return self


def _spectral_config(config: B196PilotConfig) -> SpectralRunConfig:
    b192_config = b192.B192PilotConfig(
        seed=config.seed,
        grid_sizes=(24, 32, config.grid_size),
        localizations=(1.0, config.localization),
        image_radius=1,
        workers=1,
        viscosity=config.viscosity,
        side_length=config.side_length,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
    )
    return b192._spectral_config(config.grid_size, b192_config)


def _audit(operators: SpectralOperators, state: ComplexArray) -> FieldAudit:
    indices = (-np.arange(operators.grid_size)) % operators.grid_size
    conjugate = np.conj(
        state[:, indices[:, None, None], indices[None, :, None], indices[None, None, :]]
    )
    return FieldAudit(
        hermitian_error=float(np.max(np.abs(state - conjugate))),
        divergence_error=float(np.max(np.abs(np.sum(operators.wave_numbers * state, axis=0)))),
        zero_mode_error=float(np.max(np.abs(state[:, 0, 0, 0]))),
        strict_mask_error=float(np.max(np.abs(state[:, ~operators.dealias_mask]))),
    )


def _maximum_audit(left: FieldAudit, right: FieldAudit) -> FieldAudit:
    return FieldAudit(
        hermitian_error=max(left.hermitian_error, right.hermitian_error),
        divergence_error=max(left.divergence_error, right.divergence_error),
        zero_mode_error=max(left.zero_mode_error, right.zero_mode_error),
        strict_mask_error=max(left.strict_mask_error, right.strict_mask_error),
    )


def _edge_enstrophy_fraction(
    operators: SpectralOperators, state: ComplexArray
) -> NonnegativeScalar:
    vorticity = operators.curl_hat(state)
    weights = np.sum(np.abs(vorticity) ** 2, axis=0)
    shell = np.max(np.abs(operators.mode_numbers), axis=0)
    retained_axis = operators.grid_size // 3 - 1
    return float(np.sum(weights[shell >= retained_axis - 1]) / np.sum(weights))


def _cfl_step_cap(
    operators: SpectralOperators, state: ComplexArray, cfl_number: float
) -> PositiveScalar:
    velocity = operators.inverse_real(state)
    maximum_speed = float(np.max(np.linalg.norm(velocity, axis=0)))
    maximum_retained_wave_number = math.sqrt(
        float(np.max(operators.wave_number_squared[operators.dealias_mask]))
    )
    return cfl_number / (maximum_speed * maximum_retained_wave_number)


def _etdrk2_step_with_cached_current_nonlinear(
    operators: SpectralOperators, state: ComplexArray, step_size: float, nonlinear: ComplexArray
) -> ComplexArray:
    rate = np.asarray(operators.config.viscosity * operators.wave_number_squared, dtype=np.float64)
    exponential = np.exp(-rate * step_size)
    phi_one, phi_two = _phi_arrays(rate, step_size)
    stage = operators.project(exponential * state + phi_one * nonlinear)
    nonlinear_stage = operators.nonlinear_hat(stage)
    return operators.project(stage + phi_two * (nonlinear_stage - nonlinear))


def _sample(
    operators: SpectralOperators,
    state: ComplexArray,
    nonlinear: ComplexArray,
    time: float,
    accumulated_excess: float,
    cfl_number: float,
) -> B196Sample:
    diagnostics = b192._diagnostics(operators, state, nonlinear)
    excess = diagnostics.c - 2.0 * operators.config.viscosity * diagnostics.v
    return B196Sample(
        time=time,
        kinetic_energy=diagnostics.kinetic_energy,
        enstrophy=diagnostics.enstrophy,
        dissipation=diagnostics.dissipation,
        x=diagnostics.dissipation / (2.0 * diagnostics.enstrophy),
        centered_variance=diagnostics.v,
        centered_transfer=diagnostics.c,
        r_flux=diagnostics.r_flux,
        excess_c_minus_2nu_v=excess,
        trapezoidal_excess_integral=accumulated_excess,
        edge_enstrophy_fraction=_edge_enstrophy_fraction(operators, state),
        cfl_step_cap=_cfl_step_cap(operators, state, cfl_number),
    )


def _run(config: B196PilotConfig, label: Literal["coarse", "fine"]) -> B196Run:
    step_size = config.coarse_step_size if label == "coarse" else config.fine_step_size
    step_count = round(config.horizon / step_size)
    operators = SpectralOperators(_spectral_config(config))
    state, amplitude = b192._ray_optimal_field(operators, config.localization, 1)
    initial_audit = _audit(operators, state)
    maximum_audit = initial_audit
    nonlinear = operators.nonlinear_hat(state)
    samples: list[B196Sample] = []
    accumulated_excess = 0.0
    for index in range(step_count + 1):
        sample = _sample(
            operators, state, nonlinear, index * step_size, accumulated_excess, config.cfl_number
        )
        samples.append(sample)
        maximum_audit = _maximum_audit(maximum_audit, _audit(operators, state))
        if len(samples) > 1:
            previous_sample = samples[-2]
            accumulated_excess += (
                0.5
                * (sample.time - previous_sample.time)
                * (previous_sample.excess_c_minus_2nu_v + sample.excess_c_minus_2nu_v)
            )
            samples[-1] = sample.model_copy(
                update={"trapezoidal_excess_integral": accumulated_excess}
            )
        if index < step_count:
            state = _etdrk2_step_with_cached_current_nonlinear(
                operators, state, step_size, nonlinear
            )
            nonlinear = operators.nonlinear_hat(state)
    return B196Run(
        label=label,
        step_size=step_size,
        step_count=step_count,
        final_time=config.horizon,
        ray_optimal_amplitude=amplitude,
        initial_audit=initial_audit,
        maximum_audit=maximum_audit,
        samples=tuple(samples),
        minimum_cfl_step_cap=min(sample.cfl_step_cap for sample in samples),
        maximum_edge_enstrophy_fraction=max(sample.edge_enstrophy_fraction for sample in samples),
        exact_log_x_change=math.log(samples[-1].x / samples[0].x),
        trapezoidal_identity_residual=(
            math.log(samples[-1].x / samples[0].x) - samples[-1].trapezoidal_excess_integral
        ),
        completed=True,
    )


def _comparison(coarse: B196Run, fine: B196Run) -> B196TemporalComparison:
    coarse_final = coarse.samples[-1]
    fine_final = fine.samples[-1]
    r_difference = abs(coarse_final.r_flux - fine_final.r_flux) / fine_final.r_flux
    excess_difference = abs(
        coarse_final.excess_c_minus_2nu_v - fine_final.excess_c_minus_2nu_v
    ) / abs(fine_final.excess_c_minus_2nu_v)
    integral_difference = abs(
        coarse_final.trapezoidal_excess_integral - fine_final.trapezoidal_excess_integral
    ) / abs(fine_final.trapezoidal_excess_integral)
    enstrophy_difference = abs(coarse_final.enstrophy - fine_final.enstrophy) / fine_final.enstrophy
    x_difference = abs(coarse_final.x - fine_final.x) / fine_final.x
    coarse_absolute_identity_residual = abs(coarse.trapezoidal_identity_residual)
    fine_absolute_identity_residual = abs(fine.trapezoidal_identity_residual)
    values = (
        r_difference,
        excess_difference,
        integral_difference,
        enstrophy_difference,
        x_difference,
    )
    return B196TemporalComparison(
        final_r_flux_relative_difference=r_difference,
        final_excess_relative_difference=excess_difference,
        final_integral_relative_difference=integral_difference,
        final_enstrophy_relative_difference=enstrophy_difference,
        final_x_relative_difference=x_difference,
        coarse_absolute_identity_residual=coarse_absolute_identity_residual,
        fine_absolute_identity_residual=fine_absolute_identity_residual,
        identity_residual_reduction_ratio=(
            fine_absolute_identity_residual / coarse_absolute_identity_residual
        ),
        identity_residual_reduces=True,
        temporal_agreement=all(value <= TEMPORAL_AGREEMENT_TOLERANCE for value in values),
    )


def run_b196_pilot(config: B196PilotConfig | None = None) -> B196PilotReport:
    config = B196PilotConfig() if config is None else config
    coarse = _run(config, "coarse")
    fine = _run(config, "fine")
    return B196PilotReport(
        schema_version="b196-centered-transfer-trajectory-scout-v2",
        config=config,
        coarse=coarse,
        fine=fine,
        temporal_comparison=_comparison(coarse, fine),
        spatial_gate=B196SpatialGate(
            n64_attempted=False,
            reason="absent_bounded_scout_prioritizes_completed_N48_timestep_refinement",
        ),
        truth=B196TruthBoundary(
            numerical_reconnaissance_only=True,
            strict_dealiasing_checked=True,
            bounded_n48_timestep_refinement_completed=True,
            n64_spatial_refinement_completed=False,
            trajectory_limit_proved=False,
            periodic_limit_proved=False,
            flux_inequality_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run B196 bounded centered-transfer trajectory reconnaissance."
    )
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    report = run_b196_pilot()
    serialized = report.model_dump_json(indent=2) + "\n"
    if arguments.output is None:
        sys.stdout.write(serialized)
    else:
        arguments.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
