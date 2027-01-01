from __future__ import annotations

import argparse
import hashlib
import logging
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.types import Sha256Digest

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

VERTICAL_GRID = 4096
FIXED_MAXIMUM_Z_FREQUENCY = 64
Y_CUTOFFS = (9, 11, 13)
MAXIMUM_Y_FREQUENCY = Y_CUTOFFS[-1]
VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
LOGGER = logging.getLogger(__name__)


class _B236Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class B236Configuration(_B236Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grid: PositiveInteger
    fixed_maximum_z_frequency: PositiveInteger
    y_cutoffs: tuple[PositiveInteger, PositiveInteger, PositiveInteger]

    @model_validator(mode="after")
    def canonical_contract_holds(self: Self) -> Self:
        observed_scalars = (
            self.heat_time,
            self.delta,
            self.beta,
            self.spectral_value,
            self.phase_center,
        )
        expected_scalars = (
            b234.HEAT_TIME,
            b234.DELTA,
            b234.BETA,
            b234.SPECTRAL_VALUE,
            b234.PHASE_CENTER,
        )
        if observed_scalars != expected_scalars:
            raise ValueError("B236 requires the canonical B234 heat-layer scaling")
        if self.sine_terms != b234.SINE_TERMS:
            raise ValueError("B236 requires the canonical B234 sine truncation")
        if self.vertical_grid != VERTICAL_GRID:
            raise ValueError("B236 requires the 4096-point vertical grid")
        if self.fixed_maximum_z_frequency != FIXED_MAXIMUM_Z_FREQUENCY:
            raise ValueError("B236 requires the fixed Nz=64 sweep")
        if self.y_cutoffs != Y_CUTOFFS:
            raise ValueError("B236 requires the canonical Ny=(9,11,13) extension")
        return self


class TruthBoundary(_B236Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    fixed_nz_odd_horizontal_extension_used: Literal[True]
    b235_reflection_and_residual_pipeline_reused: Literal[True]
    fft_resolved_padded_residual_computed: Literal[True]
    binary64_used: Literal[True]
    exact_b218_compact_layer_used: Literal[False]
    b227_compact_layer_theorem_applied: Literal[False]
    outward_interval_arithmetic_used: Literal[False]
    infinite_fourier_tail_bound_certified: Literal[False]
    full_infinite_residual_certified: Literal[False]
    full_feshbach_residual_certified: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B236Payload(_B236Model):
    configuration: B236Configuration
    phase: b234.PhaseDiagnostics
    cutoffs: tuple[b235.CutoffResult, b235.CutoffResult, b235.CutoffResult]
    truth: TruthBoundary

    @model_validator(mode="after")
    def rows_are_the_canonical_extension(self: Self) -> Self:
        observed = tuple((row.maximum_y_frequency, row.maximum_z_frequency) for row in self.cutoffs)
        if observed != canonical_cutoffs():
            raise ValueError("the B236 payload does not contain its three canonical rows")
        return self


class B236OddHorizontalExtensionReport(_B236Model):
    schema_version: Literal["b236-odd-horizontal-extension-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B236Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B236 reconnaissance digest does not reconstruct")
        return self


def canonical_configuration() -> B236Configuration:
    return B236Configuration(
        heat_time=b234.HEAT_TIME,
        delta=b234.DELTA,
        beta=b234.BETA,
        spectral_value=b234.SPECTRAL_VALUE,
        phase_center=b234.PHASE_CENTER,
        sine_terms=b234.SINE_TERMS,
        vertical_grid=VERTICAL_GRID,
        fixed_maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
        y_cutoffs=Y_CUTOFFS,
    )


def canonical_cutoffs() -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    return (
        (Y_CUTOFFS[0], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[1], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[2], FIXED_MAXIMUM_Z_FREQUENCY),
    )


def run_b236_odd_horizontal_extension(
    configuration: B236Configuration,
) -> B236OddHorizontalExtensionReport:
    profile_configuration = b234.deep_configuration()
    b235_configuration = b235.canonical_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    maximum_cutoff = b234.CutoffSpec(
        maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
    )
    maximum_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        profile,
        maximum_cutoff,
    )
    rows: list[b235.CutoffResult] = []
    for maximum_y, maximum_z in canonical_cutoffs():
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=maximum_y,
            maximum_z_frequency=maximum_z,
        )
        compression = b235.slice_principal_compression(
            maximum_assembly.modes,
            maximum_assembly.matrix,
            cutoff,
        )
        rows.append(
            b235._cutoff_result(
                b235_configuration,
                profile.coefficients,
                compression,
                cutoff,
            )
        )
    payload = B236Payload(
        configuration=configuration,
        phase=b234.phase_diagnostics(profile_configuration),
        cutoffs=(rows[0], rows[1], rows[2]),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            fixed_nz_odd_horizontal_extension_used=True,
            b235_reflection_and_residual_pipeline_reused=True,
            fft_resolved_padded_residual_computed=True,
            binary64_used=True,
            exact_b218_compact_layer_used=False,
            b227_compact_layer_theorem_applied=False,
            outward_interval_arithmetic_used=False,
            infinite_fourier_tail_bound_certified=False,
            full_infinite_residual_certified=False,
            full_feshbach_residual_certified=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B236OddHorizontalExtensionReport(
        schema_version="b236-odd-horizontal-extension-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b236_odd_horizontal_extension() -> B236OddHorizontalExtensionReport:
    return run_b236_odd_horizontal_extension(canonical_configuration())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B236 fixed-Nz odd-horizontal extension."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = run_canonical_b236_odd_horizontal_extension()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B236 scout=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
