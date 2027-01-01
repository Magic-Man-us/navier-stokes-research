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
from ns_persistence.experiments import centered_transfer_spatial_refinement_scout as b197
from ns_persistence.experiments import centered_transfer_trajectory_scout as b196
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import GridSize, RandomSeed

type ComplexArray = npt.NDArray[np.complex128]

DEFAULT_SEED: RandomSeed = 197_000
DEFAULT_LOCALIZATION = 1.5
DEFAULT_HORIZON = 5.0e-4
DEFAULT_MATCHED_STEP = 1.25e-6
DEFAULT_FINE_STEP = 6.25e-7
DEFAULT_CFL_NUMBER = 0.2
DEFAULT_VISCOSITY = 1.0
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
SPATIAL_RELATIVE_TOLERANCE = 5.0e-2
EDGE_ENSTROPHY_FRACTION_TOLERANCE = 1.0e-2
B197_COMMIT: Literal["511c54102d5d69afc9faae60013a3186c7644af4"] = (
    "511c54102d5d69afc9faae60013a3186c7644af4"
)
B197_PILOT_RELATIVE_PATH: Literal[
    "research/runs/b197-centered-transfer-spatial-refinement-scout/b197-pilot.json"
] = "research/runs/b197-centered-transfer-spatial-refinement-scout/b197-pilot.json"
B197_PILOT_SHA256: Literal["bca83543777215e7bd183bf6c310dc7f39cc5e37e0fb02e981840558749b5ecf"] = (
    "bca83543777215e7bd183bf6c310dc7f39cc5e37e0fb02e981840558749b5ecf"
)
B197_PILOT_PATH = Path(__file__).resolve().parents[3] / B197_PILOT_RELATIVE_PATH

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
DecisionFlag = Annotated[bool, Strict()]


class _B200Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B200PilotConfig(_B200Model):
    seed: RandomSeed = DEFAULT_SEED
    n64_grid_size: Literal[64] = 64
    n80_grid_size: Literal[80] = 80
    localization: PositiveScalar = DEFAULT_LOCALIZATION
    image_radius: Literal[1] = 1
    horizon: PositiveScalar = DEFAULT_HORIZON
    n64_fine_step_size: PositiveScalar = DEFAULT_MATCHED_STEP
    n80_coarse_step_size: PositiveScalar = DEFAULT_MATCHED_STEP
    n80_fine_step_size: PositiveScalar = DEFAULT_FINE_STEP
    cfl_number: PositiveScalar = DEFAULT_CFL_NUMBER
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE
    spatial_relative_tolerance: PositiveScalar = SPATIAL_RELATIVE_TOLERANCE
    edge_enstrophy_fraction_tolerance: PositiveScalar = EDGE_ENSTROPHY_FRACTION_TOLERANCE

    @model_validator(mode="after")
    def fixed_packet_and_refinement_schedule(self) -> Self:
        if self.seed != DEFAULT_SEED:
            raise ValueError("B200 is fixed to the pinned B197 packet seed")
        if self.localization != DEFAULT_LOCALIZATION:
            raise ValueError("B200 is fixed to the B192 lambda-1.5 packet")
        if self.viscosity != DEFAULT_VISCOSITY:
            raise ValueError("B200 is fixed to the B182 unit-viscosity normalization")
        if self.side_length != DEFAULT_SIDE_LENGTH:
            raise ValueError("B200 is fixed to the B182 side-length-2pi normalization")
        if self.n64_fine_step_size != self.n80_coarse_step_size:
            raise ValueError("B200 requires matched N64-fine and N80-coarse timesteps")
        if self.n80_coarse_step_size != 2.0 * self.n80_fine_step_size:
            raise ValueError("B200 requires exact N80 two-to-one timestep refinement")
        if self.spatial_relative_tolerance != SPATIAL_RELATIVE_TOLERANCE:
            raise ValueError("B200 fixes the declared 5-percent spatial-difference tolerance")
        if self.edge_enstrophy_fraction_tolerance != EDGE_ENSTROPHY_FRACTION_TOLERANCE:
            raise ValueError("B200 fixes the declared 1-percent edge-tail tolerance")
        for step_size in (
            self.n64_fine_step_size,
            self.n80_coarse_step_size,
            self.n80_fine_step_size,
        ):
            if not (self.horizon / step_size).is_integer():
                raise ValueError("B200 horizon must be an integral count of every timestep")
        return self


class B200SpatialRun(_B200Model):
    name: Literal["n64_fine", "n80_coarse", "n80_fine"]
    grid_size: Literal[64, 80]
    outer_axial_shells: tuple[PositiveInteger, PositiveInteger]
    edge_band_axis_minimum: PositiveInteger
    integration: b196.B196Run

    @model_validator(mode="after")
    def reconstructs_grid_specific_contract(self) -> Self:
        expected_shells = (20, 21) if self.grid_size == 64 else (25, 26)
        if self.outer_axial_shells != expected_shells:
            raise ValueError("edge band must cover the final two strictly retained axial shells")
        if self.edge_band_axis_minimum != self.outer_axial_shells[0]:
            raise ValueError("edge-band minimum drifted from outer axial shells")
        expected_label: Literal["coarse", "fine"] = (
            "coarse" if self.name == "n80_coarse" else "fine"
        )
        if self.integration.label != expected_label:
            raise ValueError("spatial-run timestep label drifted")
        return self


class B200B197Provenance(_B200Model):
    commit: Literal["511c54102d5d69afc9faae60013a3186c7644af4"]
    pilot_path: Literal[
        "research/runs/b197-centered-transfer-spatial-refinement-scout/b197-pilot.json"
    ]
    pilot_sha256: Literal["bca83543777215e7bd183bf6c310dc7f39cc5e37e0fb02e981840558749b5ecf"]
    fine_integration: b196.B196Run

    @model_validator(mode="after")
    def records_the_b197_n64_fine_reference(self) -> Self:
        if self.fine_integration.label != "fine":
            raise ValueError("B197 provenance must contain its N64 fine integration")
        return self


class B200SpatialComparison(_B200Model):
    name: Literal["matched_dt", "n80_temporally_refined"]
    reference_grid_size: Literal[64]
    comparison_grid_size: Literal[80]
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
        if self.name == "n80_temporally_refined" and (
            self.reference_step_size != 2.0 * self.comparison_step_size
        ):
            raise ValueError("refined spatial comparison has an invalid timestep ratio")
        return self


class B200CflGate(_B200Model):
    n80_coarse_step_size: PositiveScalar
    n80_fine_step_size: PositiveScalar
    n80_initial_cfl_step_cap: PositiveScalar
    n80_coarse_minimum_cfl_step_cap: PositiveScalar
    n80_fine_minimum_cfl_step_cap: PositiveScalar
    n80_coarse_preflight_safe: Literal[True]
    n80_fine_preflight_safe: Literal[True]
    n80_coarse_safe: DecisionFlag
    n80_fine_safe: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_cfl_safety(self) -> Self:
        if self.n80_coarse_minimum_cfl_step_cap > self.n80_initial_cfl_step_cap:
            raise ValueError("N80 coarse CFL cap cannot exceed its initial cap")
        if self.n80_fine_minimum_cfl_step_cap > self.n80_initial_cfl_step_cap:
            raise ValueError("N80 fine CFL cap cannot exceed its initial cap")
        if self.n80_coarse_step_size > self.n80_initial_cfl_step_cap:
            raise ValueError("N80 coarse CFL preflight is unsafe")
        if self.n80_fine_step_size > self.n80_initial_cfl_step_cap:
            raise ValueError("N80 fine CFL preflight is unsafe")
        if self.n80_coarse_safe != (
            self.n80_coarse_step_size <= self.n80_coarse_minimum_cfl_step_cap
        ):
            raise ValueError("N80 coarse CFL safety drifted")
        if self.n80_fine_safe != (self.n80_fine_step_size <= self.n80_fine_minimum_cfl_step_cap):
            raise ValueError("N80 fine CFL safety drifted")
        return self


class B200SpatialGate(_B200Model):
    spatial_relative_tolerance: PositiveScalar
    edge_enstrophy_fraction_tolerance: PositiveScalar
    matched_dt_differences_pass: DecisionFlag
    temporally_refined_differences_pass: DecisionFlag
    n80_fine_maximum_edge_enstrophy_fraction: NonnegativeScalar
    n80_edge_tail_pass: DecisionFlag
    temporal_and_cfl_pass: DecisionFlag
    spatial_gate_passed: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_spatial_gate(self) -> Self:
        if self.spatial_relative_tolerance != SPATIAL_RELATIVE_TOLERANCE:
            raise ValueError("B200 spatial relative tolerance drifted")
        if self.edge_enstrophy_fraction_tolerance != EDGE_ENSTROPHY_FRACTION_TOLERANCE:
            raise ValueError("B200 edge-tail tolerance drifted")
        if self.n80_edge_tail_pass != (
            self.n80_fine_maximum_edge_enstrophy_fraction <= self.edge_enstrophy_fraction_tolerance
        ):
            raise ValueError("N80 edge-tail gate drifted")
        if self.spatial_gate_passed != (
            self.matched_dt_differences_pass
            and self.temporally_refined_differences_pass
            and self.n80_edge_tail_pass
            and self.temporal_and_cfl_pass
        ):
            raise ValueError("overall spatial gate drifted")
        return self


class B200TruthBoundary(_B200Model):
    numerical_reconnaissance_only: Literal[True]
    strict_dealiasing_checked: Literal[True]
    n80_timestep_refinement_completed: Literal[True]
    finite_n64_n80_spatial_comparison_completed: Literal[True]
    trajectory_limit_proved: Literal[False]
    periodic_limit_proved: Literal[False]
    spatial_convergence_proved: Literal[False]
    flux_inequality_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B200PilotReport(_B200Model):
    schema_version: Literal["b200-centered-transfer-n80-refinement-scout-v1"]
    config: B200PilotConfig
    b197_provenance: B200B197Provenance | None
    n64_fine: B200SpatialRun
    n80_coarse: B200SpatialRun
    n80_fine: B200SpatialRun
    n80_temporal_comparison: b196.B196TemporalComparison
    matched_dt_spatial_comparison: B200SpatialComparison
    temporally_refined_spatial_comparison: B200SpatialComparison
    cfl_gate: B200CflGate
    spatial_gate: B200SpatialGate
    truth: B200TruthBoundary

    @model_validator(mode="after")
    def reconstructs_cross_resolution_evidence(self) -> Self:
        if (self.n64_fine.name, self.n80_coarse.name, self.n80_fine.name) != (
            "n64_fine",
            "n80_coarse",
            "n80_fine",
        ):
            raise ValueError("B200 run order drifted")
        if (self.n64_fine.grid_size, self.n80_coarse.grid_size, self.n80_fine.grid_size) != (
            self.config.n64_grid_size,
            self.config.n80_grid_size,
            self.config.n80_grid_size,
        ):
            raise ValueError("B200 grid schedule drifted")
        if self.config.horizon == DEFAULT_HORIZON:
            if self.b197_provenance is None:
                raise ValueError("default B200 pilot requires pinned B197 provenance")
            if self.n64_fine.integration != self.b197_provenance.fine_integration:
                raise ValueError("N64-fine integration drifted from the pinned B197 evidence")
        elif self.b197_provenance is not None:
            raise ValueError("short B200 runs must not claim the full-horizon B197 provenance")
        if self.n64_fine.integration.step_size != self.config.n64_fine_step_size:
            raise ValueError("N64-fine step size drifted")
        if self.n80_coarse.integration.step_size != self.config.n80_coarse_step_size:
            raise ValueError("N80-coarse step size drifted")
        if self.n80_fine.integration.step_size != self.config.n80_fine_step_size:
            raise ValueError("N80-fine step size drifted")
        if any(
            run.integration.final_time != self.config.horizon
            for run in (self.n64_fine, self.n80_coarse, self.n80_fine)
        ):
            raise ValueError("B200 horizon drifted")
        temporal = b196._comparison(self.n80_coarse.integration, self.n80_fine.integration)
        if self.n80_temporal_comparison != temporal:
            raise ValueError("N80 temporal comparison drifted")
        matched = _spatial_comparison("matched_dt", self.n64_fine, self.n80_coarse)
        if self.matched_dt_spatial_comparison != matched:
            raise ValueError("matched-dt spatial comparison drifted")
        refined = _spatial_comparison("n80_temporally_refined", self.n64_fine, self.n80_fine)
        if self.temporally_refined_spatial_comparison != refined:
            raise ValueError("temporally refined spatial comparison drifted")
        cfl_gate = _cfl_gate(self.n80_coarse, self.n80_fine)
        if self.cfl_gate != cfl_gate:
            raise ValueError("N80 CFL evidence drifted")
        spatial_gate = _spatial_gate(
            self.config,
            matched,
            refined,
            self.n80_temporal_comparison,
            cfl_gate,
            self.n80_fine,
        )
        if self.spatial_gate != spatial_gate:
            raise ValueError("B200 spatial gate drifted")
        return self


def _spectral_config(grid_size: GridSize, config: B200PilotConfig) -> SpectralRunConfig:
    b192_config = b192.B192PilotConfig(
        seed=config.seed,
        grid_sizes=(48, 64, 80),
        localizations=(1.0, config.localization),
        image_radius=config.image_radius,
        workers=1,
        viscosity=config.viscosity,
        side_length=config.side_length,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
    )
    return b192._spectral_config(grid_size, b192_config)


def verify_b197_provenance(provenance: B200B197Provenance, pilot_path: Path) -> None:
    payload = pilot_path.read_bytes()
    if sha256(payload).hexdigest() != provenance.pilot_sha256:
        raise ValueError("B197 pilot digest drifted")
    b197_report = b197.B197PilotReport.model_validate_json(payload, strict=True)
    if b197_report.n64_fine.integration != provenance.fine_integration:
        raise ValueError("B197 N64 fine integration drifted")


def _load_b197_provenance() -> B200B197Provenance:
    payload = B197_PILOT_PATH.read_bytes()
    digest = sha256(payload).hexdigest()
    if digest != B197_PILOT_SHA256:
        raise ValueError("pinned B197 pilot digest drifted")
    b197_report = b197.B197PilotReport.model_validate_json(payload, strict=True)
    provenance = B200B197Provenance(
        commit=B197_COMMIT,
        pilot_path=B197_PILOT_RELATIVE_PATH,
        pilot_sha256=digest,
        fine_integration=b197_report.n64_fine.integration,
    )
    verify_b197_provenance(provenance, B197_PILOT_PATH)
    return provenance


def _outer_axial_shells(grid_size: GridSize) -> tuple[PositiveInteger, PositiveInteger]:
    maximum_retained_axis = math.ceil(grid_size / 3.0) - 1
    return maximum_retained_axis - 1, maximum_retained_axis


def _edge_enstrophy_fraction(
    operators: SpectralOperators,
    state: ComplexArray,
    edge_band_axis_minimum: PositiveInteger,
) -> NonnegativeScalar:
    vorticity = operators.curl_hat(state)
    weights = np.sum(np.abs(vorticity) ** 2, axis=0)
    total_weight = float(np.sum(weights))
    if total_weight == 0.0:
        raise ValueError("edge enstrophy fraction requires nonzero vorticity")
    shell = np.max(np.abs(operators.mode_numbers), axis=0)
    return float(np.sum(weights[shell >= edge_band_axis_minimum]) / total_weight)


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
    config: B200PilotConfig, name: Literal["n64_fine", "n80_coarse", "n80_fine"]
) -> B200SpatialRun:
    grid_size: Literal[64, 80] = 64 if name == "n64_fine" else 80
    step_size = (
        config.n64_fine_step_size
        if name == "n64_fine"
        else config.n80_coarse_step_size
        if name == "n80_coarse"
        else config.n80_fine_step_size
    )
    integration_label: Literal["coarse", "fine"] = "coarse" if name == "n80_coarse" else "fine"
    step_count = round(config.horizon / step_size)
    operators = SpectralOperators(_spectral_config(grid_size, config))
    state, amplitude = b192._ray_optimal_field(operators, config.localization, config.image_radius)
    outer_axial_shells = _outer_axial_shells(grid_size)
    edge_band_axis_minimum = outer_axial_shells[0]
    initial_cfl_step_cap = b196._cfl_step_cap(operators, state, config.cfl_number)
    if step_size > initial_cfl_step_cap:
        raise ValueError("N80 refinement step violates the launch CFL cap")
    initial_audit = b196._audit(operators, state)
    maximum_audit = initial_audit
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
    return B200SpatialRun(
        name=name,
        grid_size=grid_size,
        outer_axial_shells=outer_axial_shells,
        edge_band_axis_minimum=edge_band_axis_minimum,
        integration=integration,
    )


def _relative_difference(reference: float, comparison: float) -> NonnegativeScalar:
    if comparison == 0.0:
        raise ValueError("spatial relative difference requires a nonzero comparison value")
    return abs(comparison - reference) / abs(comparison)


def _spatial_comparison(
    name: Literal["matched_dt", "n80_temporally_refined"],
    n64_fine: B200SpatialRun,
    n80_run: B200SpatialRun,
) -> B200SpatialComparison:
    reference = n64_fine.integration.samples[-1]
    comparison = n80_run.integration.samples[-1]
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
    return B200SpatialComparison(
        name=name,
        reference_grid_size=64,
        comparison_grid_size=80,
        reference_step_size=n64_fine.integration.step_size,
        comparison_step_size=n80_run.integration.step_size,
        final_r_flux_relative_difference=r_flux_difference,
        final_excess_relative_difference=excess_difference,
        final_integral_relative_difference=integral_difference,
        final_enstrophy_relative_difference=enstrophy_difference,
        final_x_relative_difference=x_difference,
        spatial_differences_pass=all(
            difference <= SPATIAL_RELATIVE_TOLERANCE for difference in differences
        ),
    )


def _cfl_gate(n80_coarse: B200SpatialRun, n80_fine: B200SpatialRun) -> B200CflGate:
    initial_cap = n80_coarse.integration.samples[0].cfl_step_cap
    return B200CflGate(
        n80_coarse_step_size=n80_coarse.integration.step_size,
        n80_fine_step_size=n80_fine.integration.step_size,
        n80_initial_cfl_step_cap=initial_cap,
        n80_coarse_minimum_cfl_step_cap=n80_coarse.integration.minimum_cfl_step_cap,
        n80_fine_minimum_cfl_step_cap=n80_fine.integration.minimum_cfl_step_cap,
        n80_coarse_preflight_safe=True,
        n80_fine_preflight_safe=True,
        n80_coarse_safe=(
            n80_coarse.integration.step_size <= n80_coarse.integration.minimum_cfl_step_cap
        ),
        n80_fine_safe=(n80_fine.integration.step_size <= n80_fine.integration.minimum_cfl_step_cap),
    )


def _spatial_gate(
    config: B200PilotConfig,
    matched: B200SpatialComparison,
    refined: B200SpatialComparison,
    temporal: b196.B196TemporalComparison,
    cfl_gate: B200CflGate,
    n80_fine: B200SpatialRun,
) -> B200SpatialGate:
    temporal_and_cfl_pass = (
        temporal.temporal_agreement and cfl_gate.n80_coarse_safe and cfl_gate.n80_fine_safe
    )
    n80_edge_tail_pass = (
        n80_fine.integration.maximum_edge_enstrophy_fraction
        <= config.edge_enstrophy_fraction_tolerance
    )
    return B200SpatialGate(
        spatial_relative_tolerance=config.spatial_relative_tolerance,
        edge_enstrophy_fraction_tolerance=config.edge_enstrophy_fraction_tolerance,
        matched_dt_differences_pass=matched.spatial_differences_pass,
        temporally_refined_differences_pass=refined.spatial_differences_pass,
        n80_fine_maximum_edge_enstrophy_fraction=(
            n80_fine.integration.maximum_edge_enstrophy_fraction
        ),
        n80_edge_tail_pass=n80_edge_tail_pass,
        temporal_and_cfl_pass=temporal_and_cfl_pass,
        spatial_gate_passed=(
            matched.spatial_differences_pass
            and refined.spatial_differences_pass
            and n80_edge_tail_pass
            and temporal_and_cfl_pass
        ),
    )


def run_b200_pilot(config: B200PilotConfig | None = None) -> B200PilotReport:
    config = B200PilotConfig() if config is None else config
    b197_provenance = _load_b197_provenance() if config.horizon == DEFAULT_HORIZON else None
    n64_fine = (
        B200SpatialRun(
            name="n64_fine",
            grid_size=64,
            outer_axial_shells=_outer_axial_shells(64),
            edge_band_axis_minimum=_outer_axial_shells(64)[0],
            integration=b197_provenance.fine_integration,
        )
        if b197_provenance is not None
        else _run(config, "n64_fine")
    )
    n80_coarse = _run(config, "n80_coarse")
    n80_fine = _run(config, "n80_fine")
    temporal = b196._comparison(n80_coarse.integration, n80_fine.integration)
    matched = _spatial_comparison("matched_dt", n64_fine, n80_coarse)
    refined = _spatial_comparison("n80_temporally_refined", n64_fine, n80_fine)
    cfl_gate = _cfl_gate(n80_coarse, n80_fine)
    spatial_gate = _spatial_gate(config, matched, refined, temporal, cfl_gate, n80_fine)
    return B200PilotReport(
        schema_version="b200-centered-transfer-n80-refinement-scout-v1",
        config=config,
        b197_provenance=b197_provenance,
        n64_fine=n64_fine,
        n80_coarse=n80_coarse,
        n80_fine=n80_fine,
        n80_temporal_comparison=temporal,
        matched_dt_spatial_comparison=matched,
        temporally_refined_spatial_comparison=refined,
        cfl_gate=cfl_gate,
        spatial_gate=spatial_gate,
        truth=B200TruthBoundary(
            numerical_reconnaissance_only=True,
            strict_dealiasing_checked=True,
            n80_timestep_refinement_completed=True,
            finite_n64_n80_spatial_comparison_completed=True,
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
        description="Run B200 N64-to-N80 centered-transfer spatial reconnaissance."
    )
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    report = run_b200_pilot()
    serialized = report.model_dump_json(indent=2) + "\n"
    if arguments.output is None:
        sys.stdout.write(serialized)
    else:
        arguments.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
