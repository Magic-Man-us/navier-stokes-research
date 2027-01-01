from __future__ import annotations

import argparse
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import GridSize, RandomSeed

type ComplexArray = npt.NDArray[np.complex128]
type RealArray = npt.NDArray[np.float64]
type LadderPayload = tuple[B192PilotConfig, float, GridSize]

DEFAULT_SEED: RandomSeed = 192_000
DEFAULT_GRID_SIZES: tuple[GridSize, GridSize, GridSize] = (24, 32, 48)
DEFAULT_LOCALIZATIONS: tuple[float, float] = (1.5, 2.0)
DEFAULT_IMAGE_RADIUS = 1
DEFAULT_WORKERS = 1
DEFAULT_VISCOSITY = 1.0
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
CONVERGENCE_RELATIVE_TOLERANCE = 5.0e-2
IMAGE_TAIL_ABSOLUTE_TOLERANCE = 1.0e-12
GATE_RATIO = 2.0

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
DecisionFlag = Annotated[bool, Strict()]


class _B192Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B192PilotConfig(_B192Model):
    seed: RandomSeed = DEFAULT_SEED
    grid_sizes: tuple[GridSize, GridSize, GridSize] = DEFAULT_GRID_SIZES
    localizations: tuple[PositiveScalar, PositiveScalar] = DEFAULT_LOCALIZATIONS
    image_radius: NonnegativeInteger = DEFAULT_IMAGE_RADIUS
    workers: Annotated[int, Strict(), Field(ge=1, le=32)] = DEFAULT_WORKERS
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE

    @model_validator(mode="after")
    def strict_ladder_is_memory_safe(self) -> Self:
        if self.viscosity != DEFAULT_VISCOSITY:
            raise ValueError("B192 is fixed to the B182 unit-viscosity normalization")
        if self.side_length != DEFAULT_SIDE_LENGTH:
            raise ValueError("B192 is fixed to the B182 side-length-2pi normalization")
        if tuple(sorted(self.grid_sizes)) != self.grid_sizes:
            raise ValueError("resolution ladder must be strictly ordered")
        if len(set(self.grid_sizes)) != len(self.grid_sizes):
            raise ValueError("resolution ladder must not repeat a grid")
        if self.image_radius < 1:
            raise ValueError("one-peak periodization requires at least one image layer")
        if any(3 >= grid for grid in self.grid_sizes):
            raise ValueError("strict dealiasing must retain B182 low modes")
        return self


class FieldAudit(_B192Model):
    hermitian_error: NonnegativeScalar
    divergence_error: NonnegativeScalar
    zero_mode_error: NonnegativeScalar
    strict_mask_error: NonnegativeScalar


class CenteredDiagnostics(_B192Model):
    kinetic_energy: PositiveScalar
    enstrophy: PositiveScalar
    dissipation: PositiveScalar
    q3: FiniteScalar
    stretching: FiniteScalar
    transfer: FiniteScalar
    v: PositiveScalar
    c: FiniteScalar
    r_flux: FiniteScalar
    centered_action: NonnegativeScalar

    @model_validator(mode="after")
    def reconstructs_algebra(self) -> Self:
        variance = self.q3 / self.dissipation - self.dissipation / (2.0 * self.enstrophy)
        transfer = 2.0 * self.transfer / self.dissipation - self.stretching / self.enstrophy
        if self.v != variance:
            raise ValueError("centered variance diagnostic drifted")
        if self.c != transfer:
            raise ValueError("centered transfer diagnostic drifted")
        if self.r_flux != self.c / self.v:
            raise ValueError("centered flux ratio drifted")
        return self


class B192LadderRow(_B192Model):
    localization: PositiveScalar
    grid_size: GridSize
    seed: RandomSeed
    image_radius: NonnegativeInteger
    ray_optimal_amplitude: PositiveScalar
    audit: FieldAudit
    diagnostics: CenteredDiagnostics
    direct_diagnostics: CenteredDiagnostics
    independent_recomputation_error: NonnegativeScalar

    @model_validator(mode="after")
    def direct_recomputation_and_dealiasing_hold(self) -> Self:
        if self.audit.hermitian_error > 1.0e-10 or self.audit.divergence_error > 1.0e-10:
            raise ValueError("Fourier reality or transversality diagnostic drifted")
        if self.audit.zero_mode_error != 0.0 or self.audit.strict_mask_error != 0.0:
            raise ValueError("strict dealiasing or mean-zero diagnostic drifted")
        if self.diagnostics != self.direct_diagnostics:
            raise ValueError("independent centered diagnostic recomputation drifted")
        if self.independent_recomputation_error != 0.0:
            raise ValueError("independent diagnostic error must vanish bitwise")
        return self


class B192ResolutionComparison(_B192Model):
    localization: PositiveScalar
    coarse_grid_size: GridSize
    fine_grid_size: GridSize
    coarse_r_flux: FiniteScalar
    fine_r_flux: FiniteScalar
    relative_difference: NonnegativeScalar
    converged: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_resolution_difference(self) -> Self:
        if self.fine_grid_size <= self.coarse_grid_size:
            raise ValueError("resolution comparison must refine")
        difference = abs(self.fine_r_flux - self.coarse_r_flux) / max(1.0, abs(self.fine_r_flux))
        if self.relative_difference != difference:
            raise ValueError("resolution difference drifted")
        if self.converged != (difference <= CONVERGENCE_RELATIVE_TOLERANCE):
            raise ValueError("resolution convergence flag drifted")
        return self


class B192ImageTailCheck(_B192Model):
    localization: PositiveScalar
    grid_size: GridSize
    base_image_radius: NonnegativeInteger
    extended_image_radius: NonnegativeInteger
    base_r_flux: FiniteScalar
    extended_r_flux: FiniteScalar
    r_flux_absolute_difference: NonnegativeScalar
    base_centered_action: NonnegativeScalar
    extended_centered_action: NonnegativeScalar
    centered_action_absolute_difference: NonnegativeScalar
    passed: DecisionFlag

    @model_validator(mode="after")
    def reconstructs_image_tail_differences(self) -> Self:
        if self.extended_image_radius != self.base_image_radius + 1:
            raise ValueError("image-tail check must add exactly one image layer")
        r_difference = abs(self.base_r_flux - self.extended_r_flux)
        action_difference = abs(self.base_centered_action - self.extended_centered_action)
        if self.r_flux_absolute_difference != r_difference:
            raise ValueError("image-tail flux difference drifted")
        if self.centered_action_absolute_difference != action_difference:
            raise ValueError("image-tail action difference drifted")
        if self.passed != (
            r_difference <= IMAGE_TAIL_ABSOLUTE_TOLERANCE
            and action_difference <= IMAGE_TAIL_ABSOLUTE_TOLERANCE
        ):
            raise ValueError("image-tail check flag drifted")
        return self


class B192Summary(_B192Model):
    best_localization: PositiveScalar
    best_grid_size: GridSize
    best_r_flux: FiniteScalar
    any_converged_flux_gate_passed: DecisionFlag
    gate: Literal["converged_one_peak_R_flux>=2"]
    result: Literal["gate_passed", "gate_not_passed"]


class B192TruthBoundary(_B192Model):
    numerical_reconnaissance_only: Literal[True]
    b182_periodized_gaussian_discretized: Literal[True]
    strict_dealiasing_checked: Literal[True]
    diagnostics_independently_recomputed: Literal[True]
    converged_continuum_limit_proved: Literal[False]
    flux_inequality_proved: Literal[False]
    b182_theorem_strengthened: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B192PilotReport(_B192Model):
    schema_version: Literal["b192-centered-transfer-localization-scout-v1"]
    config: B192PilotConfig
    rows: tuple[B192LadderRow, ...]
    comparisons: tuple[B192ResolutionComparison, B192ResolutionComparison]
    image_tail_check: B192ImageTailCheck
    summary: B192Summary
    truth: B192TruthBoundary

    @model_validator(mode="after")
    def reconstructs_schedule_and_summary(self) -> Self:
        expected = tuple(
            (localization, grid)
            for localization in self.config.localizations
            for grid in self.config.grid_sizes
        )
        if tuple((row.localization, row.grid_size) for row in self.rows) != expected:
            raise ValueError("localization-resolution schedule drifted")
        if any(
            row.seed != self.config.seed or row.image_radius != self.config.image_radius
            for row in self.rows
        ):
            raise ValueError("row provenance does not bind report configuration")
        final_rows = tuple(row for row in self.rows if row.grid_size == self.config.grid_sizes[-1])
        best = max(final_rows, key=lambda row: row.diagnostics.r_flux)
        if (
            self.summary.best_localization,
            self.summary.best_grid_size,
            self.summary.best_r_flux,
        ) != (best.localization, best.grid_size, best.diagnostics.r_flux):
            raise ValueError("summary extremum drifted")
        expected_comparisons = tuple(
            _comparison_for_localization(self.rows, localization, self.config.grid_sizes[-2:])
            for localization in self.config.localizations
        )
        if self.comparisons != expected_comparisons:
            raise ValueError("resolution comparisons drifted")
        expected_tail = _image_tail_check(self.rows, self.config)
        if self.image_tail_check != expected_tail:
            raise ValueError("image-tail reconstruction drifted")
        gate_passed = any(
            comparison.converged
            and _row_for(
                self.rows, comparison.localization, comparison.fine_grid_size
            ).diagnostics.r_flux
            >= GATE_RATIO
            for comparison in self.comparisons
        )
        if self.summary.any_converged_flux_gate_passed != gate_passed:
            raise ValueError("flux gate flag drifted")
        if self.summary.result != ("gate_passed" if gate_passed else "gate_not_passed"):
            raise ValueError("flux result wording drifted")
        return self


def _spectral_config(grid_size: GridSize, config: B192PilotConfig) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=grid_size,
        viscosity=config.viscosity,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=grid_size // 3 - 1,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
    )


def _periodized_potential(
    operators: SpectralOperators, localization: float, image_radius: int
) -> RealArray:
    coordinate = (
        np.arange(operators.grid_size, dtype=np.float64)
        * operators.config.side_length
        / operators.grid_size
    )
    x, y, z = np.meshgrid(coordinate, coordinate, coordinate, indexing="ij")
    potential = np.zeros(operators.velocity_shape, dtype=np.float64)
    for first in range(-image_radius, image_radius + 1):
        for second in range(-image_radius, image_radius + 1):
            for third in range(-image_radius, image_radius + 1):
                scaled_x = localization * (x - math.pi + 2.0 * math.pi * first)
                scaled_y = localization * (y - math.pi + 2.0 * math.pi * second)
                scaled_z = localization * (z - math.pi + 2.0 * math.pi * third)
                gaussian = math.pow(localization, -0.5) * np.exp(
                    -(scaled_x**2 + scaled_y**2 + scaled_z**2)
                )
                potential[1] -= scaled_x**3 * scaled_z**2 * gaussian
                potential[2] -= scaled_x**3 * scaled_y**3 * scaled_z**2 * gaussian
    return potential


def _ray_optimal_field(
    operators: SpectralOperators, localization: float, image_radius: int
) -> tuple[ComplexArray, float]:
    field = operators.project(
        operators.curl_hat(
            operators.forward(_periodized_potential(operators, localization, image_radius))
        )
    )
    nonlinear = operators.nonlinear_hat(field)
    laplacian = operators.wave_number_squared * field
    dissipation = operators.energy_inner_product(laplacian, laplacian)
    stretching = operators.energy_inner_product(laplacian, nonlinear)
    if stretching < 0.0:
        field = -field
        nonlinear = operators.nonlinear_hat(field)
        stretching = operators.energy_inner_product(
            operators.wave_number_squared * field, nonlinear
        )
    if stretching <= 0.0 or dissipation <= 0.0:
        raise ValueError("B182 discretization cannot form the positive ray-optimal amplitude")
    amplitude = 4.0 * dissipation / (3.0 * stretching)
    return np.asarray(amplitude * field, dtype=np.complex128), amplitude


def _direct_nonlinear_hat(operators: SpectralOperators, field: ComplexArray) -> ComplexArray:
    projected = operators.project(field)
    velocity = operators.inverse_real(projected)
    vorticity = operators.inverse_real(operators.curl_hat(projected))
    product = np.empty_like(velocity)
    product[0] = velocity[1] * vorticity[2] - velocity[2] * vorticity[1]
    product[1] = velocity[2] * vorticity[0] - velocity[0] * vorticity[2]
    product[2] = velocity[0] * vorticity[1] - velocity[1] * vorticity[0]
    return operators.project(operators.forward(product))


def _diagnostics(
    operators: SpectralOperators, field: ComplexArray, nonlinear: ComplexArray
) -> CenteredDiagnostics:
    laplacian = operators.wave_number_squared * field
    bi_laplacian = operators.wave_number_squared * laplacian
    kinetic_energy = 0.5 * operators.energy_inner_product(field, field)
    enstrophy = 0.5 * operators.energy_inner_product(field, laplacian)
    dissipation = operators.energy_inner_product(laplacian, laplacian)
    q3 = operators.energy_inner_product(laplacian, bi_laplacian)
    stretching = operators.energy_inner_product(laplacian, nonlinear)
    transfer = operators.energy_inner_product(bi_laplacian, nonlinear)
    variance = q3 / dissipation - dissipation / (2.0 * enstrophy)
    centered_transfer = 2.0 * transfer / dissipation - stretching / enstrophy
    centered_nonlinear = nonlinear - stretching * field / (2.0 * enstrophy)
    action = operators.energy_inner_product(
        centered_nonlinear, operators.wave_number_squared * centered_nonlinear
    ) / (dissipation * enstrophy)
    return CenteredDiagnostics(
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        dissipation=dissipation,
        q3=q3,
        stretching=stretching,
        transfer=transfer,
        v=variance,
        c=centered_transfer,
        r_flux=centered_transfer / variance,
        centered_action=action,
    )


def _audit(operators: SpectralOperators, field: ComplexArray) -> FieldAudit:
    indices = (-np.arange(operators.grid_size)) % operators.grid_size
    conjugate = np.conj(
        field[:, indices[:, None, None], indices[None, :, None], indices[None, None, :]]
    )
    return FieldAudit(
        hermitian_error=float(np.max(np.abs(field - conjugate))),
        divergence_error=float(np.max(np.abs(np.sum(operators.wave_numbers * field, axis=0)))),
        zero_mode_error=float(np.max(np.abs(field[:, 0, 0, 0]))),
        strict_mask_error=float(np.max(np.abs(field[:, ~operators.dealias_mask]))),
    )


def _row(payload: LadderPayload) -> B192LadderRow:
    config, localization, grid_size = payload
    operators = SpectralOperators(_spectral_config(grid_size, config))
    field, amplitude = _ray_optimal_field(operators, localization, config.image_radius)
    primary = _diagnostics(operators, field, operators.nonlinear_hat(field))
    direct = _diagnostics(operators, field, _direct_nonlinear_hat(operators, field))
    if primary != direct:
        raise ValueError("primary and direct B192 diagnostics differ")
    return B192LadderRow(
        localization=localization,
        grid_size=grid_size,
        seed=config.seed,
        image_radius=config.image_radius,
        ray_optimal_amplitude=amplitude,
        audit=_audit(operators, field),
        diagnostics=primary,
        direct_diagnostics=direct,
        independent_recomputation_error=0.0,
    )


def _row_for(
    rows: tuple[B192LadderRow, ...], localization: float, grid_size: GridSize
) -> B192LadderRow:
    return next(
        row for row in rows if row.localization == localization and row.grid_size == grid_size
    )


def _comparison_for_localization(
    rows: tuple[B192LadderRow, ...], localization: float, grids: tuple[GridSize, GridSize]
) -> B192ResolutionComparison:
    coarse = _row_for(rows, localization, grids[0])
    fine = _row_for(rows, localization, grids[1])
    difference = abs(fine.diagnostics.r_flux - coarse.diagnostics.r_flux) / max(
        1.0, abs(fine.diagnostics.r_flux)
    )
    return B192ResolutionComparison(
        localization=localization,
        coarse_grid_size=grids[0],
        fine_grid_size=grids[1],
        coarse_r_flux=coarse.diagnostics.r_flux,
        fine_r_flux=fine.diagnostics.r_flux,
        relative_difference=difference,
        converged=difference <= CONVERGENCE_RELATIVE_TOLERANCE,
    )


def _image_tail_check(
    rows: tuple[B192LadderRow, ...], config: B192PilotConfig
) -> B192ImageTailCheck:
    localization = config.localizations[0]
    grid_size = config.grid_sizes[-1]
    base = _row_for(rows, localization, grid_size)
    extended_config = config.model_copy(
        update={"image_radius": config.image_radius + 1, "workers": 1}
    )
    extended = _row((extended_config, localization, grid_size))
    r_difference = abs(base.diagnostics.r_flux - extended.diagnostics.r_flux)
    action_difference = abs(base.diagnostics.centered_action - extended.diagnostics.centered_action)
    return B192ImageTailCheck(
        localization=localization,
        grid_size=grid_size,
        base_image_radius=config.image_radius,
        extended_image_radius=extended_config.image_radius,
        base_r_flux=base.diagnostics.r_flux,
        extended_r_flux=extended.diagnostics.r_flux,
        r_flux_absolute_difference=r_difference,
        base_centered_action=base.diagnostics.centered_action,
        extended_centered_action=extended.diagnostics.centered_action,
        centered_action_absolute_difference=action_difference,
        passed=(
            r_difference <= IMAGE_TAIL_ABSOLUTE_TOLERANCE
            and action_difference <= IMAGE_TAIL_ABSOLUTE_TOLERANCE
        ),
    )


def run_b192_pilot(config: B192PilotConfig | None = None) -> B192PilotReport:
    config = B192PilotConfig() if config is None else config
    payloads = tuple(
        (config, localization, grid)
        for localization in config.localizations
        for grid in config.grid_sizes
    )
    if config.workers == 1:
        rows = tuple(_row(payload) for payload in payloads)
    else:
        with ThreadPoolExecutor(max_workers=config.workers) as executor:
            rows = tuple(executor.map(_row, payloads))
    comparisons = tuple(
        _comparison_for_localization(rows, localization, config.grid_sizes[-2:])
        for localization in config.localizations
    )
    image_tail_check = _image_tail_check(rows, config)
    final_rows = tuple(row for row in rows if row.grid_size == config.grid_sizes[-1])
    best = max(final_rows, key=lambda row: row.diagnostics.r_flux)
    gate_passed = any(
        comparison.converged
        and _row_for(rows, comparison.localization, comparison.fine_grid_size).diagnostics.r_flux
        >= GATE_RATIO
        for comparison in comparisons
    )
    return B192PilotReport(
        schema_version="b192-centered-transfer-localization-scout-v1",
        config=config,
        rows=rows,
        comparisons=(comparisons[0], comparisons[1]),
        image_tail_check=image_tail_check,
        summary=B192Summary(
            best_localization=best.localization,
            best_grid_size=best.grid_size,
            best_r_flux=best.diagnostics.r_flux,
            any_converged_flux_gate_passed=gate_passed,
            gate="converged_one_peak_R_flux>=2",
            result="gate_passed" if gate_passed else "gate_not_passed",
        ),
        truth=B192TruthBoundary(
            numerical_reconnaissance_only=True,
            b182_periodized_gaussian_discretized=True,
            strict_dealiasing_checked=True,
            diagnostics_independently_recomputed=True,
            converged_continuum_limit_proved=False,
            flux_inequality_proved=False,
            b182_theorem_strengthened=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run B192 centered-transfer localization reconnaissance."
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    arguments = parser.parse_args()
    report = run_b192_pilot(B192PilotConfig(workers=arguments.workers))
    serialized = report.model_dump_json(indent=2) + "\n"
    if arguments.output is None:
        sys.stdout.write(serialized)
    else:
        arguments.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
