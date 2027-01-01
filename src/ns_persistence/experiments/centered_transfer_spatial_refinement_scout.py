from __future__ import annotations

import argparse
import math
import sys
from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import centered_transfer_localization_scout as b192
from ns_persistence.experiments import centered_transfer_trajectory_scout as b196
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import GridSize, RandomSeed

type ComplexArray = npt.NDArray[np.complex128]

DEFAULT_SEED: RandomSeed = 197_000
DEFAULT_LOCALIZATION = 1.5
DEFAULT_HORIZON = 5.0e-4
DEFAULT_MATCHED_STEP = 2.5e-6
DEFAULT_FINE_STEP = 1.25e-6
DEFAULT_CFL_NUMBER = 0.2
DEFAULT_VISCOSITY = 1.0
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
SPATIAL_RELATIVE_TOLERANCE = 5.0e-2
EDGE_ENSTROPHY_FRACTION_TOLERANCE = 1.0e-2
B196_PILOT_RELATIVE_PATH: Literal[
    "research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json"
] = "research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json"
B196_PILOT_SHA256: Literal["20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8"] = (
    "20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8"
)
B196_PILOT_PATH = Path(__file__).resolve().parents[3] / B196_PILOT_RELATIVE_PATH

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
DecisionFlag = Annotated[bool, Strict()]


class _B197Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B197PilotConfig(_B197Model):
    seed: RandomSeed = DEFAULT_SEED
    n48_grid_size: Literal[48] = 48
    n64_grid_size: Literal[64] = 64
    localization: PositiveScalar = DEFAULT_LOCALIZATION
    image_radius: Literal[1] = 1
    horizon: PositiveScalar = DEFAULT_HORIZON
    n48_fine_step_size: PositiveScalar = DEFAULT_MATCHED_STEP
    n64_coarse_step_size: PositiveScalar = DEFAULT_MATCHED_STEP
    n64_fine_step_size: PositiveScalar = DEFAULT_FINE_STEP
    cfl_number: PositiveScalar = DEFAULT_CFL_NUMBER
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE
    spatial_relative_tolerance: PositiveScalar = SPATIAL_RELATIVE_TOLERANCE
    edge_enstrophy_fraction_tolerance: PositiveScalar = EDGE_ENSTROPHY_FRACTION_TOLERANCE

    @model_validator(mode="after")
    def fixed_b182_packet_and_refinement_schedule(self) -> Self:
        if self.localization != DEFAULT_LOCALIZATION:
            raise ValueError("B197 is fixed to the B192 lambda-1.5 packet")
        if self.viscosity != DEFAULT_VISCOSITY:
            raise ValueError("B197 is fixed to the B182 unit-viscosity normalization")
        if self.side_length != DEFAULT_SIDE_LENGTH:
            raise ValueError("B197 is fixed to the B182 side-length-2pi normalization")
        if self.n48_fine_step_size != self.n64_coarse_step_size:
            raise ValueError("B197 requires matched N48-fine and N64-coarse timesteps")
        if self.n64_coarse_step_size != 2.0 * self.n64_fine_step_size:
            raise ValueError("B197 requires exact N64 two-to-one timestep refinement")
        if self.spatial_relative_tolerance != SPATIAL_RELATIVE_TOLERANCE:
            raise ValueError("B197 fixes the declared 5-percent spatial-difference tolerance")
        if self.edge_enstrophy_fraction_tolerance != EDGE_ENSTROPHY_FRACTION_TOLERANCE:
            raise ValueError("B197 fixes the declared 1-percent edge-tail tolerance")
        for step_size in (
            self.n48_fine_step_size,
            self.n64_coarse_step_size,
            self.n64_fine_step_size,
        ):
            if not (self.horizon / step_size).is_integer():
                raise ValueError("B197 horizon must be an integral count of every timestep")
        return self


class B197SpatialRun(_B197Model):
    name: Literal["n48_fine", "n64_coarse", "n64_fine"]
    grid_size: Literal[48, 64]
    edge_band_axis_minimum: PositiveInteger
    integration: b196.B196Run

    @model_validator(mode="after")
    def reconstructs_grid_specific_contract(self) -> Self:
        expected_edge_band = (self.grid_size - 1) // 3 - 1
        if self.edge_band_axis_minimum != expected_edge_band:
            raise ValueError("edge band must cover the final two strictly retained axial shells")
        expected_label: Literal["coarse", "fine"] = (
            "coarse" if self.name == "n64_coarse" else "fine"
        )
        if self.integration.label != expected_label:
            raise ValueError("spatial-run timestep label drifted")
        return self


class B197B196Provenance(_B197Model):
    pilot_path: Literal["research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json"]
    pilot_sha256: Literal["20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8"]
    fine_integration: b196.B196Run

    @model_validator(mode="after")
    def records_the_b196_fine_reference(self) -> Self:
        if self.fine_integration.label != "fine":
            raise ValueError("B196 provenance must contain the fine integration")
        return self


class B197SpatialComparison(_B197Model):
    name: Literal["matched_dt", "n64_temporally_refined"]
    reference_grid_size: Literal[48]
    comparison_grid_size: Literal[64]
    reference_step_size: PositiveScalar
    comparison_step_size: PositiveScalar
    final_r_flux_relative_difference: NonnegativeScalar
    final_excess_relative_difference: NonnegativeScalar
    final_integral_relative_difference: NonnegativeScalar
    final_enstrophy_relative_difference: NonnegativeScalar
    final_x_relative_difference: NonnegativeScalar
    spatial_differences_pass: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_declared_spatial_gate(self) -> Self:
        values = (
            self.final_r_flux_relative_difference,
            self.final_excess_relative_difference,
            self.final_integral_relative_difference,
            self.final_enstrophy_relative_difference,
            self.final_x_relative_difference,
        )
        if self.spatial_differences_pass != all(
            value <= SPATIAL_RELATIVE_TOLERANCE for value in values
        ):
            raise ValueError("spatial-difference gate drifted")
        if self.name == "matched_dt" and self.reference_step_size != self.comparison_step_size:
            raise ValueError("matched-dt spatial comparison has unequal timesteps")
        if self.name == "n64_temporally_refined" and (
            self.reference_step_size != 2.0 * self.comparison_step_size
        ):
            raise ValueError("refined spatial comparison has an invalid timestep ratio")
        return self


class B197CflGate(_B197Model):
    n64_coarse_step_size: PositiveScalar
    n64_fine_step_size: PositiveScalar
    n64_initial_cfl_step_cap: PositiveScalar
    n64_coarse_minimum_cfl_step_cap: PositiveScalar
    n64_fine_minimum_cfl_step_cap: PositiveScalar
    n64_coarse_safe: DecisionFlag
    n64_fine_safe: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_cfl_safety(self) -> Self:
        if self.n64_coarse_minimum_cfl_step_cap > self.n64_initial_cfl_step_cap:
            raise ValueError("N64 coarse CFL cap cannot exceed its initial cap")
        if self.n64_fine_minimum_cfl_step_cap > self.n64_initial_cfl_step_cap:
            raise ValueError("N64 fine CFL cap cannot exceed its initial cap")
        if self.n64_coarse_safe != (
            self.n64_coarse_step_size <= self.n64_coarse_minimum_cfl_step_cap
        ):
            raise ValueError("N64 coarse CFL safety drifted")
        if self.n64_fine_safe != (self.n64_fine_step_size <= self.n64_fine_minimum_cfl_step_cap):
            raise ValueError("N64 fine CFL safety drifted")
        return self


class B197SpatialGate(_B197Model):
    spatial_relative_tolerance: PositiveScalar
    edge_enstrophy_fraction_tolerance: PositiveScalar
    matched_dt_differences_pass: DecisionFlag
    temporally_refined_differences_pass: DecisionFlag
    n64_fine_maximum_edge_enstrophy_fraction: NonnegativeScalar
    n64_edge_tail_pass: DecisionFlag
    temporal_and_cfl_pass: DecisionFlag
    spatial_gate_passed: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_spatial_gate(self) -> Self:
        if self.spatial_relative_tolerance != SPATIAL_RELATIVE_TOLERANCE:
            raise ValueError("B197 spatial relative tolerance drifted")
        if self.edge_enstrophy_fraction_tolerance != EDGE_ENSTROPHY_FRACTION_TOLERANCE:
            raise ValueError("B197 edge-tail tolerance drifted")
        if self.n64_edge_tail_pass != (
            self.n64_fine_maximum_edge_enstrophy_fraction <= self.edge_enstrophy_fraction_tolerance
        ):
            raise ValueError("N64 edge-tail gate drifted")
        if self.spatial_gate_passed != (
            self.matched_dt_differences_pass
            and self.temporally_refined_differences_pass
            and self.n64_edge_tail_pass
            and self.temporal_and_cfl_pass
        ):
            raise ValueError("overall spatial gate drifted")
        return self


class B197TruthBoundary(_B197Model):
    numerical_reconnaissance_only: Literal[True]
    strict_dealiasing_checked: Literal[True]
    n64_timestep_refinement_completed: Literal[True]
    finite_n48_n64_spatial_comparison_completed: Literal[True]
    trajectory_limit_proved: Literal[False]
    periodic_limit_proved: Literal[False]
    spatial_convergence_proved: Literal[False]
    flux_inequality_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B197PilotReport(_B197Model):
    schema_version: Literal["b197-centered-transfer-spatial-refinement-scout-v1"]
    config: B197PilotConfig
    b196_provenance: B197B196Provenance | None
    n48_fine: B197SpatialRun
    n64_coarse: B197SpatialRun
    n64_fine: B197SpatialRun
    n64_temporal_comparison: b196.B196TemporalComparison
    matched_dt_spatial_comparison: B197SpatialComparison
    temporally_refined_spatial_comparison: B197SpatialComparison
    cfl_gate: B197CflGate
    spatial_gate: B197SpatialGate
    truth: B197TruthBoundary

    @model_validator(mode="after")
    def reconstructs_cross_resolution_evidence(self) -> Self:
        if (
            self.n48_fine.name,
            self.n64_coarse.name,
            self.n64_fine.name,
        ) != ("n48_fine", "n64_coarse", "n64_fine"):
            raise ValueError("B197 run order drifted")
        if (
            self.n48_fine.grid_size,
            self.n64_coarse.grid_size,
            self.n64_fine.grid_size,
        ) != (self.config.n48_grid_size, self.config.n64_grid_size, self.config.n64_grid_size):
            raise ValueError("B197 grid schedule drifted")
        if self.n48_fine.integration.step_size != self.config.n48_fine_step_size:
            raise ValueError("N48-fine step size drifted")
        if self.config.horizon == DEFAULT_HORIZON:
            if self.b196_provenance is None:
                raise ValueError("default B197 pilot requires pinned B196 provenance")
            if self.n48_fine.integration != self.b196_provenance.fine_integration:
                raise ValueError("N48-fine integration drifted from the pinned B196 evidence")
        elif self.b196_provenance is not None:
            raise ValueError("short B197 runs must not claim the full-horizon B196 provenance")
        if self.n64_coarse.integration.step_size != self.config.n64_coarse_step_size:
            raise ValueError("N64-coarse step size drifted")
        if self.n64_fine.integration.step_size != self.config.n64_fine_step_size:
            raise ValueError("N64-fine step size drifted")
        if any(
            run.integration.final_time != self.config.horizon
            for run in (self.n48_fine, self.n64_coarse, self.n64_fine)
        ):
            raise ValueError("B197 horizon drifted")
        temporal = b196._comparison(self.n64_coarse.integration, self.n64_fine.integration)
        if self.n64_temporal_comparison != temporal:
            raise ValueError("N64 temporal comparison drifted")
        matched = _spatial_comparison("matched_dt", self.n48_fine, self.n64_coarse)
        if self.matched_dt_spatial_comparison != matched:
            raise ValueError("matched-dt spatial comparison drifted")
        refined = _spatial_comparison("n64_temporally_refined", self.n48_fine, self.n64_fine)
        if self.temporally_refined_spatial_comparison != refined:
            raise ValueError("temporally refined spatial comparison drifted")
        cfl_gate = _cfl_gate(self.n64_coarse, self.n64_fine)
        if self.cfl_gate != cfl_gate:
            raise ValueError("N64 CFL evidence drifted")
        spatial_gate = _spatial_gate(
            self.config,
            matched,
            refined,
            self.n64_temporal_comparison,
            cfl_gate,
            self.n64_fine,
        )
        if self.spatial_gate != spatial_gate:
            raise ValueError("B197 spatial gate drifted")
        return self


def _spectral_config(grid_size: GridSize, config: B197PilotConfig) -> SpectralRunConfig:
    grid_schedule: tuple[GridSize, GridSize, GridSize] = (
        (24, 32, 48) if grid_size == 48 else (24, 48, 64)
    )
    b192_config = b192.B192PilotConfig(
        seed=config.seed,
        grid_sizes=grid_schedule,
        localizations=(1.0, config.localization),
        image_radius=config.image_radius,
        workers=1,
        viscosity=config.viscosity,
        side_length=config.side_length,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
    )
    return b192._spectral_config(grid_size, b192_config)


def verify_b196_provenance(provenance: B197B196Provenance, pilot_path: Path) -> None:
    payload = pilot_path.read_bytes()
    if sha256(payload).hexdigest() != provenance.pilot_sha256:
        raise ValueError("B196 pilot digest drifted")
    b196_report = b196.B196PilotReport.model_validate_json(payload, strict=True)
    if b196_report.fine != provenance.fine_integration:
        raise ValueError("B196 fine integration drifted")


def _load_b196_provenance() -> B197B196Provenance:
    payload = B196_PILOT_PATH.read_bytes()
    digest = sha256(payload).hexdigest()
    if digest != B196_PILOT_SHA256:
        raise ValueError("pinned B196 pilot digest drifted")
    b196_report = b196.B196PilotReport.model_validate_json(payload, strict=True)
    provenance = B197B196Provenance(
        pilot_path=B196_PILOT_RELATIVE_PATH,
        pilot_sha256=digest,
        fine_integration=b196_report.fine,
    )
    verify_b196_provenance(provenance, B196_PILOT_PATH)
    return provenance


def _edge_band_axis_minimum(grid_size: GridSize) -> PositiveInteger:
    return (grid_size - 1) // 3 - 1


def _edge_enstrophy_fraction(
    operators: SpectralOperators, state: ComplexArray, edge_band_axis_minimum: PositiveInteger
) -> NonnegativeScalar:
    vorticity = operators.curl_hat(state)
    weights = np.sum(np.abs(vorticity) ** 2, axis=0)
    shell = np.max(np.abs(operators.mode_numbers), axis=0)
    return float(np.sum(weights[shell >= edge_band_axis_minimum]) / np.sum(weights))


def _sample(
    operators: SpectralOperators,
    state: ComplexArray,
    nonlinear: ComplexArray,
    time: float,
    accumulated_excess: float,
    cfl_number: float,
    edge_band_axis_minimum: PositiveInteger,
) -> b196.B196Sample:
    diagnostics = b192._diagnostics(operators, state, nonlinear)
    return b196.B196Sample(
        time=time,
        kinetic_energy=diagnostics.kinetic_energy,
        enstrophy=diagnostics.enstrophy,
        dissipation=diagnostics.dissipation,
        x=diagnostics.dissipation / (2.0 * diagnostics.enstrophy),
        centered_variance=diagnostics.v,
        centered_transfer=diagnostics.c,
        r_flux=diagnostics.r_flux,
        excess_c_minus_2nu_v=(diagnostics.c - 2.0 * operators.config.viscosity * diagnostics.v),
        trapezoidal_excess_integral=accumulated_excess,
        edge_enstrophy_fraction=_edge_enstrophy_fraction(operators, state, edge_band_axis_minimum),
        cfl_step_cap=b196._cfl_step_cap(operators, state, cfl_number),
    )


def _run(
    config: B197PilotConfig,
    name: Literal["n48_fine", "n64_coarse", "n64_fine"],
) -> B197SpatialRun:
    grid_size: Literal[48, 64] = 48 if name == "n48_fine" else 64
    step_size = (
        config.n48_fine_step_size
        if name == "n48_fine"
        else config.n64_coarse_step_size
        if name == "n64_coarse"
        else config.n64_fine_step_size
    )
    integration_label: Literal["coarse", "fine"] = "coarse" if name == "n64_coarse" else "fine"
    step_count = round(config.horizon / step_size)
    operators = SpectralOperators(_spectral_config(grid_size, config))
    state, amplitude = b192._ray_optimal_field(operators, config.localization, config.image_radius)
    initial_audit = b196._audit(operators, state)
    maximum_audit = initial_audit
    edge_band_axis_minimum = _edge_band_axis_minimum(grid_size)
    nonlinear = operators.nonlinear_hat(state)
    samples: list[b196.B196Sample] = []
    accumulated_excess = 0.0
    for index in range(step_count + 1):
        sample = _sample(
            operators,
            state,
            nonlinear,
            index * step_size,
            accumulated_excess,
            config.cfl_number,
            edge_band_axis_minimum,
        )
        samples.append(sample)
        maximum_audit = b196._maximum_audit(maximum_audit, b196._audit(operators, state))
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
            state = b196._etdrk2_step_with_cached_current_nonlinear(
                operators, state, step_size, nonlinear
            )
            nonlinear = operators.nonlinear_hat(state)
    integration = b196.B196Run(
        label=integration_label,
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
    return B197SpatialRun(
        name=name,
        grid_size=grid_size,
        edge_band_axis_minimum=edge_band_axis_minimum,
        integration=integration,
    )


def _relative_difference(reference: float, comparison: float) -> NonnegativeScalar:
    if comparison == 0.0:
        raise ValueError("spatial relative difference requires a nonzero comparison value")
    return abs(comparison - reference) / abs(comparison)


def _spatial_comparison(
    name: Literal["matched_dt", "n64_temporally_refined"],
    n48_fine: B197SpatialRun,
    n64_run: B197SpatialRun,
) -> B197SpatialComparison:
    reference = n48_fine.integration.samples[-1]
    comparison = n64_run.integration.samples[-1]
    r_flux_difference = _relative_difference(reference.r_flux, comparison.r_flux)
    excess_difference = _relative_difference(
        reference.excess_c_minus_2nu_v, comparison.excess_c_minus_2nu_v
    )
    integral_difference = _relative_difference(
        reference.trapezoidal_excess_integral, comparison.trapezoidal_excess_integral
    )
    enstrophy_difference = _relative_difference(reference.enstrophy, comparison.enstrophy)
    x_difference = _relative_difference(reference.x, comparison.x)
    differences = (
        r_flux_difference,
        excess_difference,
        integral_difference,
        enstrophy_difference,
        x_difference,
    )
    return B197SpatialComparison(
        name=name,
        reference_grid_size=48,
        comparison_grid_size=64,
        reference_step_size=n48_fine.integration.step_size,
        comparison_step_size=n64_run.integration.step_size,
        final_r_flux_relative_difference=r_flux_difference,
        final_excess_relative_difference=excess_difference,
        final_integral_relative_difference=integral_difference,
        final_enstrophy_relative_difference=enstrophy_difference,
        final_x_relative_difference=x_difference,
        spatial_differences_pass=all(
            difference <= SPATIAL_RELATIVE_TOLERANCE for difference in differences
        ),
    )


def _cfl_gate(n64_coarse: B197SpatialRun, n64_fine: B197SpatialRun) -> B197CflGate:
    initial_cap = n64_coarse.integration.samples[0].cfl_step_cap
    return B197CflGate(
        n64_coarse_step_size=n64_coarse.integration.step_size,
        n64_fine_step_size=n64_fine.integration.step_size,
        n64_initial_cfl_step_cap=initial_cap,
        n64_coarse_minimum_cfl_step_cap=n64_coarse.integration.minimum_cfl_step_cap,
        n64_fine_minimum_cfl_step_cap=n64_fine.integration.minimum_cfl_step_cap,
        n64_coarse_safe=(
            n64_coarse.integration.step_size <= n64_coarse.integration.minimum_cfl_step_cap
        ),
        n64_fine_safe=(n64_fine.integration.step_size <= n64_fine.integration.minimum_cfl_step_cap),
    )


def _spatial_gate(
    config: B197PilotConfig,
    matched: B197SpatialComparison,
    refined: B197SpatialComparison,
    temporal: b196.B196TemporalComparison,
    cfl_gate: B197CflGate,
    n64_fine: B197SpatialRun,
) -> B197SpatialGate:
    temporal_and_cfl_pass = (
        temporal.temporal_agreement and cfl_gate.n64_coarse_safe and cfl_gate.n64_fine_safe
    )
    n64_edge_tail_pass = (
        n64_fine.integration.maximum_edge_enstrophy_fraction
        <= config.edge_enstrophy_fraction_tolerance
    )
    return B197SpatialGate(
        spatial_relative_tolerance=config.spatial_relative_tolerance,
        edge_enstrophy_fraction_tolerance=config.edge_enstrophy_fraction_tolerance,
        matched_dt_differences_pass=matched.spatial_differences_pass,
        temporally_refined_differences_pass=refined.spatial_differences_pass,
        n64_fine_maximum_edge_enstrophy_fraction=(
            n64_fine.integration.maximum_edge_enstrophy_fraction
        ),
        n64_edge_tail_pass=n64_edge_tail_pass,
        temporal_and_cfl_pass=temporal_and_cfl_pass,
        spatial_gate_passed=(
            matched.spatial_differences_pass
            and refined.spatial_differences_pass
            and n64_edge_tail_pass
            and temporal_and_cfl_pass
        ),
    )


def run_b197_pilot(config: B197PilotConfig | None = None) -> B197PilotReport:
    config = B197PilotConfig() if config is None else config
    b196_provenance = _load_b196_provenance() if config.horizon == DEFAULT_HORIZON else None
    n48_fine = (
        B197SpatialRun(
            name="n48_fine",
            grid_size=48,
            edge_band_axis_minimum=_edge_band_axis_minimum(48),
            integration=b196_provenance.fine_integration,
        )
        if b196_provenance is not None
        else _run(config, "n48_fine")
    )
    n64_coarse = _run(config, "n64_coarse")
    n64_fine = _run(config, "n64_fine")
    temporal = b196._comparison(n64_coarse.integration, n64_fine.integration)
    matched = _spatial_comparison("matched_dt", n48_fine, n64_coarse)
    refined = _spatial_comparison("n64_temporally_refined", n48_fine, n64_fine)
    cfl_gate = _cfl_gate(n64_coarse, n64_fine)
    spatial_gate = _spatial_gate(config, matched, refined, temporal, cfl_gate, n64_fine)
    return B197PilotReport(
        schema_version="b197-centered-transfer-spatial-refinement-scout-v1",
        config=config,
        b196_provenance=b196_provenance,
        n48_fine=n48_fine,
        n64_coarse=n64_coarse,
        n64_fine=n64_fine,
        n64_temporal_comparison=temporal,
        matched_dt_spatial_comparison=matched,
        temporally_refined_spatial_comparison=refined,
        cfl_gate=cfl_gate,
        spatial_gate=spatial_gate,
        truth=B197TruthBoundary(
            numerical_reconnaissance_only=True,
            strict_dealiasing_checked=True,
            n64_timestep_refinement_completed=True,
            finite_n48_n64_spatial_comparison_completed=True,
            trajectory_limit_proved=False,
            periodic_limit_proved=False,
            spatial_convergence_proved=False,
            flux_inequality_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run B197 N48-to-N64 centered-transfer spatial reconnaissance."
    )
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    report = run_b197_pilot()
    serialized = report.model_dump_json(indent=2) + "\n"
    if arguments.output is None:
        sys.stdout.write(serialized)
    else:
        arguments.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
