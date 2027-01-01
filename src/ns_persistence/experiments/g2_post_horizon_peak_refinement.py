from __future__ import annotations

# The numerical bootstrap must observe the process before NumPy is imported.
# ruff: noqa: I001

import argparse
from collections.abc import Callable, Sequence
import ctypes
import errno
from hashlib import sha256
import logging
from math import copysign, fsum, isfinite, pi, sqrt
import os
from pathlib import Path
import resource
import subprocess
from sys import float_info
import sys
from time import monotonic
from typing import Annotated, Literal, Protocol, Self

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)
from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY as NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,
)
from ns_persistence._numerical_bootstrap import (
    NUMPY_IMPORTED_BEFORE_PACKAGE as NUMPY_IMPORTED_BEFORE_PACKAGE,
)

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator

from ns_persistence.diagnostics import (
    LU_DOERING_DENOMINATOR_FACTOR,
    LU_DOERING_NUMERATOR,
    advective_cfl,
    composite_simpson_prefixes,
)
from ns_persistence.experiments import g2_optimizer_reconnaissance as reconnaissance
from ns_persistence.experiments import (
    g2_trajectory_depletion_diagnostics as sealed_diagnostic,
)
from ns_persistence.g2_optimizer import enstrophy as optimizer_enstrophy
from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    BinaryContent,
    BudgetResidual,
    CflNumber,
    DiagnosticValue,
    Enstrophy,
    EnstrophyProduction,
    EnstrophyShellFraction,
    EvidenceDirectory,
    FourierMode,
    FourierVelocityField,
    G2OptimizerFourierField,
    G2OptimizerRelativeError,
    GatePassedFlag,
    GridSize,
    Helicity,
    IntegrationStepCount,
    InvariantError,
    KineticEnergy,
    KineticEnergyDerivative,
    LuDoeringRatio,
    NonblankText,
    Palinstrophy,
    PhysicalTime,
    RunId,
    Sha256Digest,
    StepIndex,
    TimeStep,
    ExitCode,
    VortexStretching,
    freeze_optimizer_fourier_field,
    WaveNumberField,
)


logger = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[3]


PLAN_SHA256: Sha256Digest = "08c1f95bc7f3ddddc25896340d5e50f0cd149c301a3156744ee9df79d43e1056"
DESIGN_SHA256: Sha256Digest = "f5b97bd3d5ea7ef1c8d03f51abe467dc3296c3886a23c755587d9c61fd1914ad"
AMENDMENT_SHA256: Sha256Digest = "90e87f3901a97879883061fd8d27a05fcb2e3d9502bda46a10af6c5932ec57be"
FROZEN_BASE_COMMIT: NonblankText = "ac375e0b8fe1f8c2567b902c7ca9d5fd8ffce31e"
FROZEN_CONFIG_SHA256: Sha256Digest = (
    "d36f9dbbc0fde9d8bbd271e5588ed04484f35bc9d16d8c935f320917406e0068"
)
SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256: Sha256Digest = (
    "2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69"
)
SOURCE_RECONNAISSANCE_RESULT_SHA256: Sha256Digest = (
    "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
)
SOURCE_FIXED_FIELD_RESULT_SHA256: Sha256Digest = (
    "a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db"
)
INITIAL_INTEGRATED_STATE_SHA256: Sha256Digest = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d"
)
FIFTH_INTEGRATED_STATE_SHA256: Sha256Digest = (
    "f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa"
)

T_POST: PhysicalTime = 0.12
COMMON_ANALYSIS_STEP: TimeStep = 0.0005
COMMON_STATE_COUNT: StepIndex = 241
EVENT_SEARCH_START: PhysicalTime = 0.015
EVENT_BRACKET_RIGHT_CEILING: PhysicalTime = 0.105
DECAY_INTERVAL: PhysicalTime = 0.015
VISCOSITY: DiagnosticValue = 0.01
DERIVATIVE_MARGIN_FACTOR: DiagnosticValue = 1.0e-8
HERMITE_ROUNDOFF_FACTOR: DiagnosticValue = 4096.0
TEMPORAL_ORDER_MINIMUM: DiagnosticValue = 3.5
SPATIAL_RELATIVE_CEILING: DiagnosticValue = 1.0e-3
TEMPORAL_RELATIVE_CEILING: DiagnosticValue = 2.5e-4
CHI_SPATIAL_ABSOLUTE_CEILING: DiagnosticValue = 1.0e-3
CHI_TEMPORAL_ABSOLUTE_CEILING: DiagnosticValue = 2.5e-4
SHARED_STATE_CEILING: DiagnosticValue = 1.0e-3
DENOMINATOR_FLOOR: DiagnosticValue = 1.0e-30
STATE_DTYPE = np.dtype("<c16")

type G2PostHorizonRole = Literal[
    "initial_optimizer_field",
    "accepted_iteration_5_field",
]
type G2TimeStepLabel = Literal["h0", "h1", "h2"]
type G2ObservableKind = Literal["smooth", "peak_time", "chi", "collocation"]
type G2CheckpointStatus = Literal[
    "candidate_resolution_inconclusive",
    "candidate_scientific_failed",
    "candidate_scientific_passed",
]
type G2FailurePhase = Literal["rk_stage", "terminal", "endpoint_diagnostic"]
type G2FailureKind = Literal["nonfinite", "stage_cfl", "structural"]
type G2CommandMode = Literal["run", "replay", "independent"]
type G2InfrastructurePhase = Literal[
    "preflight",
    "schema",
    "hash",
    "filesystem",
    "wall",
    "rss",
    "replay",
    "independent",
]
type G2AuthorizedSourcePath = Literal[
    "pyproject.toml",
    "uv.lock",
    "research/g2-post-horizon-independent-seal-amendment.md",
    "research/g2-post-horizon-frozen-config.json",
    "research/g2-post-horizon-peak-refinement-plan.md",
    "research/g2-post-horizon-python-design.md",
    "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
    "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
    "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
    "tests/test_g2_post_horizon_independent_verifier.py",
    "tests/test_g2_post_horizon_peak_refinement.py",
    "tests/test_g2_post_horizon_e2_seal.py",
]
type G2SampleSeries = tuple[G2PostHorizonDiagnosticSample, ...]
type G2SampleMap = dict[tuple[RunId, G2PostHorizonRole], G2SampleSeries]
type G2RkStageCflValues = tuple[CflNumber, CflNumber, CflNumber, CflNumber]
type G2ChiQuantity = Literal["chi_cancellation", "chi_magnitude"]

NATIVE_LEDGER_NAME: Literal["native-ledger.jsonl"] = "native-ledger.jsonl"
BALANCE_PREFIX_NAME: Literal["balance-prefixes.jsonl"] = "balance-prefixes.jsonl"
STATE_FILE_NAME: Literal["states.bin"] = "states.bin"
RUN_MANIFEST_NAME: Literal["run-manifest.json"] = "run-manifest.json"
FAILURE_FILE_NAME: Literal["failure.json"] = "failure.json"
CAMPAIGN_REPORT_NAME: Literal["campaign-report.json"] = "campaign-report.json"
ARTIFACT_INDEX_NAME: Literal["artifact-index.json"] = "artifact-index.json"
INFRASTRUCTURE_OUTCOME_NAME: Literal["infrastructure-invalid.json"] = "infrastructure-invalid.json"
DISK_PREFLIGHT_MINIMUM_BYTES: StepIndex = 64 * 2**30
MEMORY_PREFLIGHT_MINIMUM_BYTES: StepIndex = 64 * 2**30
PRESPAWN_RSS_MAXIMUM_BYTES: StepIndex = 16 * 2**30
WORKER_ADDRESS_SPACE_MAXIMUM_BYTES: StepIndex = 16 * 2**30
AGGREGATE_RSS_MAXIMUM_BYTES: StepIndex = 96 * 2**30
WORKER_WALL_MAXIMUM_SECONDS: DiagnosticValue = 12.0 * 60.0 * 60.0
CAMPAIGN_WALL_MAXIMUM_SECONDS: DiagnosticValue = 24.0 * 60.0 * 60.0


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class _TransientFieldModel(_StrictFrozenModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        arbitrary_types_allowed=True,
    )


class G2NumericalConfiguration(_StrictFrozenModel):
    configuration_id: RunId
    grid_size: GridSize
    timestep_label: G2TimeStepLabel
    time_step: TimeStep
    step_count: IntegrationStepCount
    common_state_stride: StepIndex
    maximum_complete_ball_mode: StepIndex

    @model_validator(mode="after")
    def configuration_is_frozen(self) -> Self:
        timestep_by_label: dict[G2TimeStepLabel, TimeStep] = {
            "h0": 0.00025,
            "h1": 0.000125,
            "h2": 0.0000625,
        }
        expected_time_step = timestep_by_label[self.timestep_label]
        if (
            self.grid_size not in (48, 96)
            or self.time_step != expected_time_step
            or self.step_count != round(T_POST / expected_time_step)
            or self.common_state_stride != round(COMMON_ANALYSIS_STEP / expected_time_step)
            or self.maximum_complete_ball_mode != (self.grid_size - 1) // 3
            or self.configuration_id != f"n{self.grid_size}-{self.timestep_label}"
        ):
            raise ValueError("post-horizon numerical configuration changed")
        return self

    def integration_config(self) -> FixedStepIntegrationConfig:
        return FixedStepIntegrationConfig(
            grid_size=self.grid_size,
            viscosity=VISCOSITY,
            side_length=1.0,
            seed=0,
            active_bandwidth=None,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
            final_time=T_POST,
            time_step=self.time_step,
            step_count=self.step_count,
        )


class G2PostHorizonProtocol(_StrictFrozenModel):
    schema_version: Literal["g2-post-horizon-peak-refinement-v1"]
    plan_sha256: Sha256Digest
    run_count: Literal[12]
    roles: tuple[
        Literal["initial_optimizer_field"],
        Literal["accepted_iteration_5_field"],
    ]
    configurations: tuple[
        G2NumericalConfiguration,
        G2NumericalConfiguration,
        G2NumericalConfiguration,
        G2NumericalConfiguration,
        G2NumericalConfiguration,
        G2NumericalConfiguration,
    ]

    @model_validator(mode="after")
    def protocol_is_canonical(self) -> Self:
        expected = ("n48-h0", "n48-h1", "n48-h2", "n96-h0", "n96-h1", "n96-h2")
        if (
            self.plan_sha256 != PLAN_SHA256
            or tuple(item.configuration_id for item in self.configurations) != expected
            or self.roles != ("initial_optimizer_field", "accepted_iteration_5_field")
        ):
            raise ValueError("post-horizon protocol changed")
        return self


class G2PeakSeriesPoint(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    enstrophy: Enstrophy
    stretching: DiagnosticValue
    palinstrophy: Palinstrophy
    enstrophy_derivative: EnstrophyProduction

    @model_validator(mode="after")
    def derivative_is_direct_balance(self) -> Self:
        if self.enstrophy_derivative != self.stretching - VISCOSITY * self.palinstrophy:
            raise ValueError("peak-series derivative does not satisfy the direct balance")
        return self


class G2HermitePeakEvent(_StrictFrozenModel):
    left_index: StepIndex
    right_index: StepIndex
    derivative_margin: DiagnosticValue
    root: DiagnosticValue
    peak_time: PhysicalTime
    peak_enstrophy: Enstrophy
    second_derivative: DiagnosticValue


class G2HermiteSolution(_StrictFrozenModel):
    root: DiagnosticValue
    peak_enstrophy: Enstrophy
    second_derivative: DiagnosticValue


class G2RefinementValues(_StrictFrozenModel):
    n48_h0: DiagnosticValue
    n48_h1: DiagnosticValue
    n48_h2: DiagnosticValue
    n96_h0: DiagnosticValue
    n96_h1: DiagnosticValue
    n96_h2: DiagnosticValue

    def canonical(self) -> tuple[DiagnosticValue, ...]:
        return (
            self.n48_h0,
            self.n48_h1,
            self.n48_h2,
            self.n96_h0,
            self.n96_h1,
            self.n96_h2,
        )


class G2RefinementRow(_StrictFrozenModel):
    observable: RunId
    kind: G2ObservableKind
    values: G2RefinementValues
    roundoff_floor: DiagnosticValue
    temporal_difference: DiagnosticValue
    spatial_difference: DiagnosticValue
    uncertainty: DiagnosticValue
    n48_order_or_floor_passed: GatePassedFlag
    n96_order_or_floor_passed: GatePassedFlag
    refinement_ceiling_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def row_is_reconstructed(self) -> Self:
        expected = _refinement_components(self.kind, self.values)
        actual = (
            self.roundoff_floor,
            self.temporal_difference,
            self.spatial_difference,
            self.uncertainty,
            self.n48_order_or_floor_passed,
            self.n96_order_or_floor_passed,
            self.refinement_ceiling_passed,
            self.passed,
        )
        if actual != expected:
            raise ValueError("post-horizon refinement row does not reconstruct")
        return self


class G2ModalTailSummary(_StrictFrozenModel):
    grid_size: GridSize
    radial_tail_enstrophy_fraction: EnstrophyShellFraction
    exterior_ball_enstrophy_fraction: EnstrophyShellFraction
    buffer_enstrophy_fraction: EnstrophyShellFraction
    buffer_palinstrophy_fraction: EnstrophyShellFraction
    common_outer_enstrophy_fraction: EnstrophyShellFraction | None
    common_outer_palinstrophy_fraction: EnstrophyShellFraction | None
    peak_enstrophy_mode: FourierMode
    peak_palinstrophy_mode: FourierMode
    modal_interiority_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def summary_is_self_consistent(self) -> Self:
        if self.grid_size not in (48, 96):
            raise ValueError("modal tail grid is outside the frozen hierarchy")
        maximum_mode = (self.grid_size - 1) // 3
        expected_interiority = (
            sum(component**2 for component in self.peak_enstrophy_mode) < maximum_mode**2
            and sum(component**2 for component in self.peak_palinstrophy_mode) < maximum_mode**2
        )
        expected_tail = (
            self.buffer_enstrophy_fraction <= (1.0e-4 if self.grid_size == 48 else 1.0e-8)
            and self.buffer_palinstrophy_fraction <= (1.0e-3 if self.grid_size == 48 else 1.0e-7)
            and (
                self.grid_size == 48
                or (
                    self.common_outer_enstrophy_fraction is not None
                    and self.common_outer_enstrophy_fraction <= 1.0e-4
                    and self.common_outer_palinstrophy_fraction is not None
                    and self.common_outer_palinstrophy_fraction <= 1.0e-3
                )
            )
        )
        common_fields_match_grid = (
            self.common_outer_enstrophy_fraction is None
            and self.common_outer_palinstrophy_fraction is None
            if self.grid_size == 48
            else self.common_outer_enstrophy_fraction is not None
            and self.common_outer_palinstrophy_fraction is not None
        )
        if (
            self.exterior_ball_enstrophy_fraction > self.radial_tail_enstrophy_fraction
            or not common_fields_match_grid
            or self.modal_interiority_passed is not expected_interiority
            or self.passed is not (expected_interiority and expected_tail)
        ):
            raise ValueError("modal tail summary does not reconstruct")
        return self


class G2SharedStateComparison(_StrictFrozenModel):
    spatial_core_relative_error: G2OptimizerRelativeError
    temporal_core_relative_error: G2OptimizerRelativeError
    spatial_enstrophy_relative_error: G2OptimizerRelativeError
    temporal_enstrophy_relative_error: G2OptimizerRelativeError
    passed: GatePassedFlag

    @model_validator(mode="after")
    def comparison_is_reconstructed(self) -> Self:
        expected = all(
            value <= SHARED_STATE_CEILING
            for value in (
                self.spatial_core_relative_error,
                self.temporal_core_relative_error,
                self.spatial_enstrophy_relative_error,
                self.temporal_enstrophy_relative_error,
            )
        )
        if self.passed is not expected:
            raise ValueError("shared-state comparison does not reconstruct")
        return self


class G2RunResourceMeasurements(_StrictFrozenModel):
    process_id: StepIndex
    started_monotonic: DiagnosticValue
    ended_monotonic: DiagnosticValue
    maximum_rss_bytes: StepIndex

    @model_validator(mode="after")
    def measurements_are_ordered(self) -> Self:
        if self.process_id == 0 or self.ended_monotonic < self.started_monotonic:
            raise ValueError("run resource measurements are invalid")
        return self


class G2FailureMetadata(_StrictFrozenModel):
    phase: G2FailurePhase
    failure_kind: G2FailureKind
    last_valid_index: StepIndex
    attempted_index: StepIndex
    rk_stage_cfl_values: G2RkStageCflValues | None
    terminal_cfl: CflNumber | None
    offending_value: DiagnosticValue | None
    ceiling: DiagnosticValue | None

    @model_validator(mode="after")
    def failure_is_reconstructed(self) -> Self:
        if self.attempted_index != self.last_valid_index + 1:
            raise ValueError("failed prefix attempted index is not contiguous")
        cfl_values_complete = self.rk_stage_cfl_values is not None and self.terminal_cfl is not None
        if self.failure_kind == "stage_cfl":
            if self.rk_stage_cfl_values is None or self.terminal_cfl is None:
                raise ValueError("stage-CFL failure metadata is invalid")
            if (
                self.phase != "rk_stage"
                or self.offending_value is None
                or self.offending_value != max(*self.rk_stage_cfl_values, self.terminal_cfl)
                or self.offending_value <= 0.4
                or self.ceiling != 0.4
            ):
                raise ValueError("stage-CFL failure metadata is invalid")
        elif self.offending_value is not None or self.ceiling is not None:
            raise ValueError("non-scalar failure metadata cannot carry a scalar")
        phase_kind_cfl_is_valid = (
            (
                self.phase == "rk_stage"
                and self.failure_kind == "nonfinite"
                and self.rk_stage_cfl_values is None
                and self.terminal_cfl is None
            )
            or (
                self.phase == "terminal"
                and self.failure_kind == "nonfinite"
                and self.rk_stage_cfl_values is not None
                and self.terminal_cfl is None
            )
            or (
                self.phase == "rk_stage"
                and self.failure_kind in ("structural", "stage_cfl")
                and cfl_values_complete
            )
            or (
                self.phase == "endpoint_diagnostic"
                and self.failure_kind in ("nonfinite", "structural")
                and cfl_values_complete
            )
        )
        if not phase_kind_cfl_is_valid:
            raise ValueError("failure CFL evidence is incomplete for its phase")
        return self


class G2CompletedRun(_StrictFrozenModel):
    kind: Literal["completed"]
    run_id: RunId
    configuration_id: RunId
    role: G2PostHorizonRole
    sample_count: StepIndex
    state_count: StepIndex
    balance_prefix_count: StepIndex
    terminal_index: StepIndex
    terminal_time: PhysicalTime
    resources: G2RunResourceMeasurements
    resolution_passed: GatePassedFlag

    @model_validator(mode="after")
    def completed_counts_are_exact(self) -> Self:
        configuration = configuration_by_id(self.configuration_id)
        if (
            self.sample_count != configuration.step_count + 1
            or self.state_count != COMMON_STATE_COUNT
            or self.balance_prefix_count != configuration.step_count // 2
            or self.terminal_index != configuration.step_count
            or self.terminal_time != T_POST
        ):
            raise ValueError("completed run counts do not match the frozen schedule")
        return self


class G2FailedPrefixRun(_StrictFrozenModel):
    kind: Literal["failed_prefix"]
    run_id: RunId
    configuration_id: RunId
    role: G2PostHorizonRole
    last_valid_index: StepIndex
    attempted_index: StepIndex
    failure: G2FailureMetadata
    resources: G2RunResourceMeasurements

    @model_validator(mode="after")
    def failed_prefix_is_contiguous(self) -> Self:
        if (
            self.attempted_index != self.last_valid_index + 1
            or self.failure.last_valid_index != self.last_valid_index
            or self.failure.attempted_index != self.attempted_index
        ):
            raise ValueError("failed prefix attempted index is not contiguous")
        return self


G2RunEnvelope = Annotated[G2CompletedRun | G2FailedPrefixRun, Field(discriminator="kind")]
G2_RUN_ENVELOPE_ADAPTER: TypeAdapter[G2RunEnvelope] = TypeAdapter(G2RunEnvelope)


class G2CheckpointDecision(_StrictFrozenModel):
    all_runs_completed: GatePassedFlag
    resolution_passed: GatePassedFlag
    event_passed: GatePassedFlag
    scientific_signs_passed: GatePassedFlag
    public_reintegration_passed: GatePassedFlag
    status: G2CheckpointStatus

    @model_validator(mode="after")
    def status_has_frozen_precedence(self) -> Self:
        if not self.all_runs_completed or not self.resolution_passed:
            expected: G2CheckpointStatus = "candidate_resolution_inconclusive"
        elif not self.event_passed or not self.scientific_signs_passed:
            expected = "candidate_scientific_failed"
        else:
            expected = "candidate_scientific_passed"
        if self.status != expected:
            raise ValueError("checkpoint status does not follow frozen precedence")
        return self


class G2EventEvaluation(_StrictFrozenModel):
    configuration_id: RunId
    event: G2HermitePeakEvent | None
    failure: NonblankText | None
    passed: GatePassedFlag

    @model_validator(mode="after")
    def evaluation_is_discriminated(self) -> Self:
        succeeded = self.event is not None and self.failure is None
        if self.passed is not succeeded or (self.event is None) is (self.failure is None):
            raise ValueError("event evaluation discriminator is invalid")
        return self


class G2PeakInteriority(_StrictFrozenModel):
    configuration_id: RunId
    earliest_global_maximum_index: StepIndex
    event_bracket_contains_global_maximum: GatePassedFlag
    every_competing_sample_separated: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def interiority_is_reconstructed(self) -> Self:
        expected = (
            self.event_bracket_contains_global_maximum and self.every_competing_sample_separated
        )
        if self.passed is not expected:
            raise ValueError("peak interiority does not reconstruct")
        return self


class G2BetweenFieldDecomposition(_StrictFrozenModel):
    configuration_id: RunId
    physical_time: PhysicalTime
    enstrophy_difference: DiagnosticValue
    initial_enstrophy_difference: DiagnosticValue
    integrated_stretching_difference: DiagnosticValue
    integrated_viscous_difference: DiagnosticValue
    relative_residual: BudgetResidual
    passed: GatePassedFlag

    @model_validator(mode="after")
    def decomposition_is_reconstructed(self) -> Self:
        residual = abs(
            self.enstrophy_difference
            - self.initial_enstrophy_difference
            - self.integrated_stretching_difference
            - self.integrated_viscous_difference
        ) / max(
            abs(self.enstrophy_difference),
            abs(self.initial_enstrophy_difference),
            abs(self.integrated_stretching_difference),
            abs(self.integrated_viscous_difference),
            1.0e-14,
        )
        if self.relative_residual != residual or self.passed is not (residual <= 1.0e-3):
            raise ValueError("between-field decomposition does not reconstruct")
        return self


class G2ChiConfigurationSummary(_StrictFrozenModel):
    configuration_id: RunId
    cancellation_contrast_at_fixed: DiagnosticValue
    cancellation_contrast_at_anchor: DiagnosticValue
    cancellation_contrast_at_decay: DiagnosticValue
    magnitude_contrast_at_fixed: DiagnosticValue
    magnitude_contrast_at_anchor: DiagnosticValue
    magnitude_contrast_at_decay: DiagnosticValue
    mean_cancellation_contrast: DiagnosticValue
    mean_magnitude_contrast: DiagnosticValue
    mean_difference: DiagnosticValue

    @model_validator(mode="after")
    def mean_difference_is_reconstructed(self) -> Self:
        if self.mean_difference != (self.mean_cancellation_contrast - self.mean_magnitude_contrast):
            raise ValueError("chi mean difference does not reconstruct")
        return self


class G2ChiFailure(_StrictFrozenModel):
    configuration_id: RunId
    role: G2PostHorizonRole
    step_index: StepIndex
    quantity: G2ChiQuantity

    @model_validator(mode="after")
    def failure_names_a_native_endpoint(self) -> Self:
        configuration = configuration_by_id(self.configuration_id)
        if self.step_index > configuration.step_count:
            raise ValueError("chi failure step is outside its native ledger")
        return self


class G2SharedStateAtTime(_StrictFrozenModel):
    role: G2PostHorizonRole
    common_index: StepIndex
    physical_time: PhysicalTime
    comparison: G2SharedStateComparison

    @model_validator(mode="after")
    def common_time_is_exact(self) -> Self:
        if self.physical_time != self.common_index * COMMON_ANALYSIS_STEP:
            raise ValueError("shared-state common time changed")
        return self


def _expected_observable_kinds(
    include_chi: GatePassedFlag,
) -> dict[RunId, G2ObservableKind]:
    expected: dict[RunId, G2ObservableKind] = {
        "peak-time": "peak_time",
        "peak-enstrophy": "smooth",
        "peak-amplification": "smooth",
        "postpeak-decay": "smooth",
        "anchor-enstrophy-advantage": "smooth",
        "terminal-enstrophy-advantage": "smooth",
    }
    for role in ("initial", "fifth"):
        for label in ("fixed", "terminal"):
            for primitive in (
                "kinetic-energy",
                "enstrophy",
                "helicity",
                "palinstrophy",
                "stretching",
            ):
                expected[f"{role}-{primitive}-{label}"] = "smooth"
    for label in ("fixed", "anchor", "decay", "terminal"):
        for term in ("stretching", "viscous", "enstrophy"):
            expected[f"decomposition-{term}-{label}"] = "smooth"
    if include_chi:
        for kind in ("cancel", "magnitude"):
            for label in ("fixed", "anchor", "decay"):
                expected[f"chi-{kind}-{label}"] = "chi"
        expected["chi-cancel-mean"] = "chi"
        expected["chi-magnitude-mean"] = "chi"
        expected["chi-mean-difference"] = "chi"
    return expected


class G2ScientificAggregate(_StrictFrozenModel):
    reference_anchor: PhysicalTime
    reference_decay_time: PhysicalTime
    peak_interiority: tuple[G2PeakInteriority, ...]
    decompositions: tuple[G2BetweenFieldDecomposition, ...]
    chi_summaries: tuple[G2ChiConfigurationSummary, ...]
    chi_failure: G2ChiFailure | None
    refinement_rows: tuple[G2RefinementRow, ...]
    shared_states: tuple[G2SharedStateAtTime, ...]
    peak_interiority_passed: GatePassedFlag
    amplification_passed: GatePassedFlag
    decay_passed: GatePassedFlag
    scientific_signs_passed: GatePassedFlag

    @model_validator(mode="after")
    def aggregate_conjunctions_reconstruct(self) -> Self:
        configurations = frozen_g2_post_horizon_protocol().configurations
        configuration_ids = tuple(item.configuration_id for item in configurations)
        expected_decompositions = tuple(
            (configuration.configuration_id, physical_time)
            for configuration in configurations
            for physical_time in (
                EVENT_SEARCH_START,
                self.reference_anchor,
                self.reference_decay_time,
                T_POST,
            )
        )
        expected_shared = tuple(
            (role, common_index)
            for role in frozen_g2_post_horizon_protocol().roles
            for common_index in range(COMMON_STATE_COUNT)
        )
        row_by_name = {row.observable: row for row in self.refinement_rows}
        row_names_are_unique = len(row_by_name) == len(self.refinement_rows)

        def every_value_above(name: RunId, threshold: DiagnosticValue = 0.0) -> bool:
            row = row_by_name[name]
            return all(value - threshold > row.uncertainty for value in row.values.canonical())

        def every_value_below(name: RunId) -> bool:
            row = row_by_name[name]
            return all(value < -row.uncertainty for value in row.values.canonical())

        required_sign_rows = {
            "peak-amplification",
            "anchor-enstrophy-advantage",
            "terminal-enstrophy-advantage",
            "postpeak-decay",
            "peak-enstrophy",
            *(
                f"decomposition-{term}-{label}"
                for label in ("fixed", "anchor", "decay", "terminal")
                for term in ("stretching", "viscous", "enstrophy")
            ),
        }
        chi_rows = {
            f"chi-{kind}-{label}"
            for kind in ("cancel", "magnitude")
            for label in ("fixed", "anchor", "decay")
        } | {"chi-cancel-mean", "chi-magnitude-mean", "chi-mean-difference"}
        expected_kinds = _expected_observable_kinds(self.chi_failure is None)
        rows_are_complete = (
            row_names_are_unique
            and tuple((row.observable, row.kind) for row in self.refinement_rows)
            == tuple(expected_kinds.items())
            and required_sign_rows.issubset(row_by_name)
            and ((self.chi_failure is not None) or chi_rows.issubset(row_by_name))
        )
        if rows_are_complete:
            decomposition_rows_match = all(
                row_by_name[f"decomposition-stretching-{label}"].values.canonical()[
                    configuration_index
                ]
                == decomposition.integrated_stretching_difference
                and row_by_name[f"decomposition-viscous-{label}"].values.canonical()[
                    configuration_index
                ]
                == decomposition.integrated_viscous_difference
                and row_by_name[f"decomposition-enstrophy-{label}"].values.canonical()[
                    configuration_index
                ]
                == decomposition.enstrophy_difference
                for configuration_index in range(len(configuration_ids))
                for label, decomposition in zip(
                    ("fixed", "anchor", "decay", "terminal"),
                    self.decompositions[4 * configuration_index : 4 * configuration_index + 4],
                    strict=True,
                )
            )
            chi_rows_match = self.chi_failure is not None or all(
                row_by_name[row_name].values.canonical()[configuration_index] == value
                for configuration_index, summary in enumerate(self.chi_summaries)
                for row_name, value in (
                    ("chi-cancel-fixed", summary.cancellation_contrast_at_fixed),
                    ("chi-cancel-anchor", summary.cancellation_contrast_at_anchor),
                    ("chi-cancel-decay", summary.cancellation_contrast_at_decay),
                    ("chi-magnitude-fixed", summary.magnitude_contrast_at_fixed),
                    ("chi-magnitude-anchor", summary.magnitude_contrast_at_anchor),
                    ("chi-magnitude-decay", summary.magnitude_contrast_at_decay),
                    ("chi-cancel-mean", summary.mean_cancellation_contrast),
                    ("chi-magnitude-mean", summary.mean_magnitude_contrast),
                    ("chi-mean-difference", summary.mean_difference),
                )
            )
            peak_values = row_by_name["peak-enstrophy"].values.canonical()
            decay_row = row_by_name["postpeak-decay"]
            decay_expected = all(
                decay_value > decay_row.uncertainty and decay_value >= 1.0e-3 * peak_value
                for decay_value, peak_value in zip(
                    decay_row.values.canonical(), peak_values, strict=True
                )
            )
            amplification_expected = every_value_above("peak-amplification", 1.0)
            sign_checks = [
                every_value_above("anchor-enstrophy-advantage"),
                every_value_above("terminal-enstrophy-advantage"),
            ]
            for label in ("fixed", "anchor", "decay", "terminal"):
                sign_checks.extend(
                    (
                        every_value_above(f"decomposition-stretching-{label}"),
                        every_value_below(f"decomposition-viscous-{label}"),
                        every_value_above(f"decomposition-enstrophy-{label}"),
                    )
                )
            if self.chi_failure is None:
                sign_checks.extend(every_value_above(name) for name in sorted(chi_rows))
            else:
                sign_checks.append(False)
            signs_expected = all(sign_checks)
        else:
            decomposition_rows_match = False
            chi_rows_match = False
            amplification_expected = False
            decay_expected = False
            signs_expected = False
        if (
            self.reference_anchor < EVENT_SEARCH_START
            or self.reference_decay_time != self.reference_anchor + DECAY_INTERVAL
            or len(self.peak_interiority) != 6
            or len(self.decompositions) != 24
            or (len(self.chi_summaries) == 6) is not (self.chi_failure is None)
            or len(self.chi_summaries) not in (0, 6)
            or len(self.shared_states) != 2 * COMMON_STATE_COUNT
            or tuple(item.configuration_id for item in self.peak_interiority) != configuration_ids
            or tuple((item.configuration_id, item.physical_time) for item in self.decompositions)
            != expected_decompositions
            or tuple(item.configuration_id for item in self.chi_summaries)
            not in ((), configuration_ids)
            or tuple((item.role, item.common_index) for item in self.shared_states)
            != expected_shared
            or not rows_are_complete
            or not decomposition_rows_match
            or not chi_rows_match
            or self.peak_interiority_passed
            is not all(item.passed for item in self.peak_interiority)
            or self.amplification_passed is not amplification_expected
            or self.decay_passed is not decay_expected
            or self.scientific_signs_passed is not signs_expected
        ):
            raise ValueError("scientific aggregate shape or conjunction changed")
        return self


class G2ArtifactLayout(_StrictFrozenModel):
    configuration_id: RunId
    native_ledger_name: Literal["native-ledger.jsonl"]
    balance_prefix_name: Literal["balance-prefixes.jsonl"]
    state_file_name: Literal["states.bin"]
    manifest_name: Literal["run-manifest.json"]
    state_dtype: Literal["<c16"]
    state_order: Literal["C"]
    state_shape: tuple[Literal[3], StepIndex, StepIndex, StepIndex]
    bytes_per_state: StepIndex
    completed_state_count: StepIndex
    completed_state_bytes: StepIndex

    @model_validator(mode="after")
    def layout_is_reconstructed(self) -> Self:
        configuration = configuration_by_id(self.configuration_id)
        mode_count = 2 * configuration.maximum_complete_ball_mode + 1
        expected_shape = (3, mode_count, mode_count, mode_count)
        expected_bytes = 3 * mode_count**3 * np.dtype("<c16").itemsize
        if (
            self.state_shape != expected_shape
            or self.bytes_per_state != expected_bytes
            or self.completed_state_count != COMMON_STATE_COUNT
            or self.completed_state_bytes != COMMON_STATE_COUNT * expected_bytes
        ):
            raise ValueError("post-horizon artifact layout does not reconstruct")
        return self


class G2ResourcePreflight(_StrictFrozenModel):
    available_disk_bytes: StepIndex
    available_memory_bytes: StepIndex
    prespawn_process_tree_rss_bytes: StepIndex
    requested_workers: StepIndex
    effective_workers: StepIndex
    passed: GatePassedFlag

    @model_validator(mode="after")
    def resource_gate_is_reconstructed(self) -> Self:
        expected = (
            self.available_disk_bytes >= 64 * 2**30
            and self.available_memory_bytes >= 64 * 2**30
            and self.prespawn_process_tree_rss_bytes <= 16 * 2**30
            and 1 <= self.requested_workers <= 6
            and 1 <= self.effective_workers <= self.requested_workers
            and self.effective_workers <= 6
        )
        if self.passed is not expected:
            raise ValueError("post-horizon resource preflight does not reconstruct")
        return self


class G2AuthorizedSourceFile(_StrictFrozenModel):
    path: G2AuthorizedSourcePath
    sha256: Sha256Digest


class G2SourceAuthorization(_StrictFrozenModel):
    head_commit: NonblankText
    git_status_porcelain: Literal[""]
    files: tuple[G2AuthorizedSourceFile, ...]

    @model_validator(mode="after")
    def authorization_is_clean_and_complete(self) -> Self:
        expected_paths = (
            "pyproject.toml",
            "research/g2-post-horizon-frozen-config.json",
            "research/g2-post-horizon-independent-seal-amendment.md",
            "research/g2-post-horizon-peak-refinement-plan.md",
            "research/g2-post-horizon-python-design.md",
            "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
            "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
            "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
            "tests/test_g2_post_horizon_independent_verifier.py",
            "tests/test_g2_post_horizon_peak_refinement.py",
            "tests/test_g2_post_horizon_e2_seal.py",
            "uv.lock",
        )
        if (
            len(self.head_commit) != 40
            or any(character not in "0123456789abcdef" for character in self.head_commit)
            or tuple(item.path for item in self.files) != expected_paths
        ):
            raise ValueError("source authorization is not a clean committed snapshot")
        return self


class G2ArtifactFileDigest(_StrictFrozenModel):
    path: Literal[
        "balance-prefixes.jsonl",
        "failure.json",
        "native-ledger.jsonl",
        "states.bin",
    ]
    byte_count: StepIndex
    sha256: Sha256Digest


class G2RunManifestPayload(_StrictFrozenModel):
    schema_version: Literal["g2-post-horizon-run-manifest-v1"]
    plan_sha256: Sha256Digest
    source_trajectory_diagnostic_sha256: Sha256Digest
    attempt_marker_sha256: Sha256Digest
    authorized_head_commit: NonblankText
    initial_state_sha256: Sha256Digest
    run_id: RunId
    configuration: G2NumericalConfiguration
    role: G2PostHorizonRole
    layout: G2ArtifactLayout
    envelope: G2RunEnvelope
    resource_preflight: G2ResourcePreflight
    files: tuple[G2ArtifactFileDigest, ...]

    @model_validator(mode="after")
    def payload_is_bound_to_run(self) -> Self:
        expected_paths = (
            (
                BALANCE_PREFIX_NAME,
                FAILURE_FILE_NAME,
                NATIVE_LEDGER_NAME,
                STATE_FILE_NAME,
            )
            if isinstance(self.envelope, G2FailedPrefixRun)
            else (BALANCE_PREFIX_NAME, NATIVE_LEDGER_NAME, STATE_FILE_NAME)
        )
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
            or len(self.authorized_head_commit) != 40
            or self.run_id != self.envelope.run_id
            or self.configuration.configuration_id != self.envelope.configuration_id
            or self.role != self.envelope.role
            or self.layout.configuration_id != self.configuration.configuration_id
            or tuple(item.path for item in self.files) != expected_paths
        ):
            raise ValueError("run manifest payload is not canonically bound")
        state_file = next(item for item in self.files if item.path == STATE_FILE_NAME)
        expected_state_count = (
            self.envelope.state_count
            if isinstance(self.envelope, G2CompletedRun)
            else self.envelope.last_valid_index // self.configuration.common_state_stride + 1
        )
        if state_file.byte_count != expected_state_count * self.layout.bytes_per_state:
            raise ValueError("run manifest retained-state byte count changed")
        return self


class G2RunManifest(_StrictFrozenModel):
    payload: G2RunManifestPayload
    run_digest: Sha256Digest

    @model_validator(mode="after")
    def digest_is_reconstructed(self) -> Self:
        if self.run_digest != run_digest_from_payload(self.payload):
            raise ValueError("run manifest digest does not reconstruct")
        return self


class G2CampaignResourceMeasurements(_StrictFrozenModel):
    requested_workers: StepIndex
    effective_workers: Literal[1]
    process_ids: tuple[StepIndex]
    started_monotonic: DiagnosticValue
    ended_monotonic: DiagnosticValue
    maximum_per_worker_rss_bytes: StepIndex
    maximum_aggregate_rss_bytes: StepIndex
    address_space_guard_supported: Literal[True]

    @model_validator(mode="after")
    def telemetry_is_reconstructed(self) -> Self:
        if (
            not 1 <= self.requested_workers <= 6
            or len(self.process_ids) != self.effective_workers
            or any(process_id == 0 for process_id in self.process_ids)
            or self.ended_monotonic < self.started_monotonic
            or self.maximum_per_worker_rss_bytes > self.maximum_aggregate_rss_bytes
            or self.maximum_per_worker_rss_bytes > WORKER_ADDRESS_SPACE_MAXIMUM_BYTES
            or self.maximum_aggregate_rss_bytes > AGGREGATE_RSS_MAXIMUM_BYTES
        ):
            raise ValueError("campaign resource telemetry is invalid")
        return self


class G2CampaignReport(_StrictFrozenModel):
    kind: Literal["campaign"]
    schema_version: Literal["g2-post-horizon-campaign-v1"]
    mode: G2CommandMode
    plan_sha256: Sha256Digest
    frozen_config_sha256: Sha256Digest
    run_manifests: tuple[G2RunManifest, ...]
    event_evaluations: tuple[G2EventEvaluation, ...]
    aggregate: G2ScientificAggregate | None
    all_runs_completed: GatePassedFlag
    all_run_resolution_gates_passed: GatePassedFlag
    decision: G2CheckpointDecision | None
    public_reintegration_passed: GatePassedFlag
    independent_implementation: Literal[False]
    input_checkpoint_tree_sha256: Sha256Digest | None
    attempt_marker_sha256: Sha256Digest
    source_authorization_after: G2SourceAuthorization
    resources: G2CampaignResourceMeasurements

    @model_validator(mode="after")
    def report_has_canonical_coverage(self) -> Self:
        protocol = frozen_g2_post_horizon_protocol()
        all_run_ids = tuple(
            f"g2-post-{configuration.configuration_id}-{role}"
            for configuration in protocol.configurations
            for role in protocol.roles
        )
        expected = (
            tuple(run_id for run_id in all_run_ids if "-n96-h2-" in run_id)
            if self.mode == "independent"
            else all_run_ids
        )
        envelopes = tuple(manifest.payload.envelope for manifest in self.run_manifests)
        completed = all(isinstance(envelope, G2CompletedRun) for envelope in envelopes)
        run_resolution = completed and all(
            envelope.resolution_passed
            for envelope in envelopes
            if isinstance(envelope, G2CompletedRun)
        )
        if self.mode == "independent":
            resolution = run_resolution
            decision_is_valid = (
                not self.event_evaluations
                and self.aggregate is None
                and self.decision is None
                and not self.public_reintegration_passed
            )
        else:
            expected_event_ids = tuple(
                configuration.configuration_id for configuration in protocol.configurations
            )
            event_shape = (
                tuple(item.configuration_id for item in self.event_evaluations)
                == expected_event_ids
            )
            event_passed = event_shape and all(item.passed for item in self.event_evaluations)
            aggregate_resolution = self.aggregate is not None and all(
                (
                    all(row.passed for row in self.aggregate.refinement_rows),
                    all(item.passed for item in self.aggregate.decompositions),
                    all(item.comparison.passed for item in self.aggregate.shared_states),
                )
            )
            resolution = run_resolution and (not event_passed or aggregate_resolution)
            scientific_signs = (
                self.aggregate is not None
                and self.aggregate.peak_interiority_passed
                and self.aggregate.amplification_passed
                and self.aggregate.decay_passed
                and self.aggregate.scientific_signs_passed
            )
            expected_status: G2CheckpointStatus
            if not completed or not resolution:
                expected_status = "candidate_resolution_inconclusive"
            elif not event_passed or not scientific_signs:
                expected_status = "candidate_scientific_failed"
            else:
                expected_status = "candidate_scientific_passed"
            decision_is_valid = (
                self.decision is not None
                and self.decision.all_runs_completed is completed
                and self.decision.resolution_passed is resolution
                and self.decision.event_passed is event_passed
                and self.decision.scientific_signs_passed is scientific_signs
                and self.decision.public_reintegration_passed is self.public_reintegration_passed
                and self.decision.status == expected_status
                and (event_passed is (self.aggregate is not None))
                and self.public_reintegration_passed is (self.mode == "replay")
                and (not run_resolution or event_shape)
            )
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or tuple(manifest.payload.run_id for manifest in self.run_manifests) != expected
            or self.all_runs_completed is not completed
            or self.all_run_resolution_gates_passed is not resolution
            or not decision_is_valid
            or self.independent_implementation
            or (self.input_checkpoint_tree_sha256 is None) is (self.mode != "run")
            or any(
                manifest.payload.resource_preflight.requested_workers
                != self.resources.requested_workers
                or manifest.payload.resource_preflight.effective_workers
                != self.resources.effective_workers
                or manifest.payload.resource_preflight
                != self.run_manifests[0].payload.resource_preflight
                or manifest.payload.authorized_head_commit
                != self.source_authorization_after.head_commit
                for manifest in self.run_manifests
            )
        ):
            raise ValueError("campaign report does not reconstruct")
        run_resources = tuple(envelope.resources for envelope in envelopes)
        if run_resources and (
            self.resources.process_ids != tuple(sorted({item.process_id for item in run_resources}))
            or self.resources.maximum_per_worker_rss_bytes
            != max(item.maximum_rss_bytes for item in run_resources)
            or self.resources.started_monotonic
            > min(item.started_monotonic for item in run_resources)
            or self.resources.ended_monotonic < max(item.ended_monotonic for item in run_resources)
        ):
            raise ValueError("campaign resource telemetry does not match its runs")
        return self


class G2ArtifactTreeEntry(_StrictFrozenModel):
    path: NonblankText
    byte_count: StepIndex
    sha256: Sha256Digest


class G2CampaignArtifactIndexPayload(_StrictFrozenModel):
    schema_version: Literal["g2-post-horizon-artifact-index-v1"]
    attempt_marker_sha256: Sha256Digest
    frozen_config_sha256: Sha256Digest
    campaign_report_sha256: Sha256Digest
    entries: tuple[G2ArtifactTreeEntry, ...]

    @model_validator(mode="after")
    def entries_are_canonical(self) -> Self:
        paths = tuple(item.path for item in self.entries)
        if (
            paths != tuple(sorted(paths))
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or len(paths) != len(set(paths))
            or ARTIFACT_INDEX_NAME in paths
            or "attempt.json" not in paths
            or CAMPAIGN_REPORT_NAME not in paths
        ):
            raise ValueError("campaign artifact index entries are not canonical")
        return self


class G2CampaignArtifactIndex(_StrictFrozenModel):
    payload: G2CampaignArtifactIndexPayload
    tree_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        if self.tree_sha256 != campaign_tree_digest(self.payload):
            raise ValueError("campaign artifact tree digest does not reconstruct")
        return self


class G2InfrastructureSealedChild(_StrictFrozenModel):
    run_id: RunId
    manifest_sha256: Sha256Digest


class G2InfrastructureInvalidOutcome(_StrictFrozenModel):
    kind: Literal["infrastructure_invalid"]
    schema_version: Literal["g2-post-horizon-infrastructure-invalid-v1"]
    mode: G2CommandMode
    phase: G2InfrastructurePhase
    error_type: NonblankText
    message: NonblankText
    plan_sha256: Sha256Digest
    command: tuple[NonblankText, ...]
    requested_workers: StepIndex
    effective_workers: Literal[0, 1]
    started_monotonic: DiagnosticValue
    ended_monotonic: DiagnosticValue
    source_authorization: G2SourceAuthorization | None
    resource_preflight: G2ResourcePreflight | None
    observed_process_ids: tuple[StepIndex, ...]
    maximum_aggregate_rss_bytes: StepIndex
    sealed_children: tuple[G2InfrastructureSealedChild, ...]
    staging_path: NonblankText
    staging_exists: GatePassedFlag
    status: Literal["infrastructure_invalid"]

    @model_validator(mode="after")
    def failure_is_ordered(self) -> Self:
        if (
            not self.command
            or not 1 <= self.requested_workers <= 6
            or self.effective_workers > self.requested_workers
            or self.ended_monotonic < self.started_monotonic
            or len(self.observed_process_ids) != self.effective_workers
            or any(process_id == 0 for process_id in self.observed_process_ids)
            or tuple(item.run_id for item in self.sealed_children)
            != tuple(sorted(item.run_id for item in self.sealed_children))
            or (
                self.resource_preflight is not None
                and (
                    self.resource_preflight.requested_workers != self.requested_workers
                    or self.effective_workers > self.resource_preflight.effective_workers
                )
            )
        ):
            raise ValueError("infrastructure-invalid outcome is malformed")
        return self


G2AttemptOutcome = Annotated[
    G2CampaignReport | G2InfrastructureInvalidOutcome,
    Field(discriminator="kind"),
]
G2_ATTEMPT_OUTCOME_ADAPTER: TypeAdapter[G2AttemptOutcome] = TypeAdapter(G2AttemptOutcome)


class G2AttemptMarker(_StrictFrozenModel):
    schema_version: Literal["g2-post-horizon-attempt-v1"]
    mode: G2CommandMode
    plan_sha256: Sha256Digest
    frozen_config_sha256: Sha256Digest
    source_reconnaissance_result_sha256: Sha256Digest
    source_fixed_field_result_sha256: Sha256Digest
    source_trajectory_diagnostic_sha256: Sha256Digest
    initial_integrated_state_sha256: Sha256Digest
    fifth_integrated_state_sha256: Sha256Digest
    protocol: G2PostHorizonProtocol
    initial_n48_sha256: Sha256Digest
    fifth_n48_sha256: Sha256Digest
    initial_n96_sha256: Sha256Digest
    fifth_n96_sha256: Sha256Digest
    numerical_thread_environment: tuple[tuple[NonblankText, Literal["1"]], ...]
    resource_preflight: G2ResourcePreflight
    source_authorization: G2SourceAuthorization
    command: tuple[NonblankText, ...]

    @model_validator(mode="after")
    def attempt_is_bound_to_frozen_authorities(self) -> Self:
        expected_environment = tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT)
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or self.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
            or self.source_fixed_field_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256
            or self.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
            or self.initial_integrated_state_sha256 != INITIAL_INTEGRATED_STATE_SHA256
            or self.fifth_integrated_state_sha256 != FIFTH_INTEGRATED_STATE_SHA256
            or self.initial_n48_sha256 != INITIAL_INTEGRATED_STATE_SHA256
            or self.fifth_n48_sha256 != FIFTH_INTEGRATED_STATE_SHA256
            or self.numerical_thread_environment != expected_environment
            or not self.resource_preflight.passed
            or not self.command
        ):
            raise ValueError("attempt marker is not bound to frozen authorities")
        return self


class G2CliArguments(_StrictFrozenModel):
    mode: G2CommandMode
    output_directory: EvidenceDirectory
    checkpoint_directory: EvidenceDirectory | None
    requested_workers: StepIndex

    @model_validator(mode="after")
    def invocation_is_complete(self) -> Self:
        if (
            not self.output_directory.is_absolute()
            or self.output_directory == Path("/")
            or (self.mode != "run") is not (self.checkpoint_directory is not None)
            or self.requested_workers < 1
            or self.requested_workers > 6
        ):
            raise ValueError("post-horizon CLI invocation is invalid")
        if self.checkpoint_directory is not None and not self.checkpoint_directory.is_absolute():
            raise ValueError("checkpoint directory must be absolute")
        return self


class G2TrajectoryExecutionRequest(_TransientFieldModel):
    run_id: RunId
    configuration: G2NumericalConfiguration
    role: G2PostHorizonRole
    initial_state: G2OptimizerFourierField


class G2AuthoritativeStates(_TransientFieldModel):
    initial_n48: G2OptimizerFourierField
    fifth_n48: G2OptimizerFourierField
    initial_n96: G2OptimizerFourierField
    fifth_n96: G2OptimizerFourierField

    @model_validator(mode="after")
    def state_shapes_and_hashes_are_authoritative(self) -> Self:
        if (
            self.initial_n48.shape != (3, 48, 48, 48)
            or self.fifth_n48.shape != (3, 48, 48, 48)
            or self.initial_n96.shape != (3, 96, 96, 96)
            or self.fifth_n96.shape != (3, 96, 96, 96)
            or authoritative_field_hash(self.initial_n48) != INITIAL_INTEGRATED_STATE_SHA256
            or authoritative_field_hash(self.fifth_n48) != FIFTH_INTEGRATED_STATE_SHA256
        ):
            raise ValueError("post-horizon authoritative states changed")
        return self


class G2TrajectoryExecutor(Protocol):
    def __call__(self, request: G2TrajectoryExecutionRequest) -> G2RunEnvelope: ...


class G2ReplayVerifier(Protocol):
    def __call__(self, envelopes: tuple[G2RunEnvelope, ...]) -> GatePassedFlag: ...


class G2IndependentVerifier(Protocol):
    def __call__(self, reference_run_ids: tuple[RunId, RunId]) -> GatePassedFlag: ...


def frozen_g2_post_horizon_protocol() -> G2PostHorizonProtocol:
    def configuration(
        grid_size: GridSize,
        label: G2TimeStepLabel,
        time_step: TimeStep,
    ) -> G2NumericalConfiguration:
        return G2NumericalConfiguration(
            configuration_id=f"n{grid_size}-{label}",
            grid_size=grid_size,
            timestep_label=label,
            time_step=time_step,
            step_count=round(T_POST / time_step),
            common_state_stride=round(COMMON_ANALYSIS_STEP / time_step),
            maximum_complete_ball_mode=(grid_size - 1) // 3,
        )

    configurations = (
        configuration(48, "h0", 0.00025),
        configuration(48, "h1", 0.000125),
        configuration(48, "h2", 0.0000625),
        configuration(96, "h0", 0.00025),
        configuration(96, "h1", 0.000125),
        configuration(96, "h2", 0.0000625),
    )
    return G2PostHorizonProtocol(
        schema_version="g2-post-horizon-peak-refinement-v1",
        plan_sha256=PLAN_SHA256,
        run_count=12,
        roles=("initial_optimizer_field", "accepted_iteration_5_field"),
        configurations=configurations,
    )


def load_frozen_g2_post_horizon_protocol(
    path: EvidenceDirectory = PROJECT_ROOT / "research/g2-post-horizon-frozen-config.json",
) -> G2PostHorizonProtocol:
    raw = path.read_bytes()
    if (
        sha256(raw).hexdigest() != FROZEN_CONFIG_SHA256
        or not raw.endswith(b"\n")
        or raw.endswith(b"\n\n")
    ):
        raise RuntimeError("frozen post-horizon configuration artifact changed")
    loaded = G2PostHorizonProtocol.model_validate_json(raw, strict=True)
    expected = frozen_g2_post_horizon_protocol()
    if loaded != expected or raw != expected.model_dump_json().encode("utf-8") + b"\n":
        raise RuntimeError("frozen post-horizon configuration does not reconstruct")
    return loaded


def configuration_by_id(configuration_id: RunId) -> G2NumericalConfiguration:
    try:
        return next(
            configuration
            for configuration in frozen_g2_post_horizon_protocol().configurations
            if configuration.configuration_id == configuration_id
        )
    except StopIteration as error:
        raise ValueError("unknown post-horizon configuration") from error


def analysis_anchor(event_time: PhysicalTime) -> PhysicalTime:
    quotient = event_time / COMMON_ANALYSIS_STEP
    nearest = round(quotient)
    if event_time == nearest * COMMON_ANALYSIS_STEP:
        return event_time
    return (int(np.floor(quotient)) + 1) * COMMON_ANALYSIS_STEP


def _relative_error(left: DiagnosticValue, right: DiagnosticValue) -> G2OptimizerRelativeError:
    return abs(left - right) / max(abs(left), abs(right), DENOMINATOR_FLOOR)


def _hermite_value(
    left_enstrophy: Enstrophy,
    right_enstrophy: Enstrophy,
    left_derivative: EnstrophyProduction,
    right_derivative: EnstrophyProduction,
    time_step: TimeStep,
    root: DiagnosticValue,
) -> DiagnosticValue:
    coefficient_a = fsum(
        (
            2.0 * left_enstrophy,
            -2.0 * right_enstrophy,
            time_step * left_derivative,
            time_step * right_derivative,
        )
    )
    coefficient_b = fsum(
        (
            -3.0 * left_enstrophy,
            3.0 * right_enstrophy,
            -2.0 * time_step * left_derivative,
            -time_step * right_derivative,
        )
    )
    coefficient_c = time_step * left_derivative
    return ((coefficient_a * root + coefficient_b) * root + coefficient_c) * root + left_enstrophy


def solve_hermite_peak(
    left_enstrophy: Enstrophy,
    right_enstrophy: Enstrophy,
    left_derivative: EnstrophyProduction,
    right_derivative: EnstrophyProduction,
    time_step: TimeStep,
    derivative_margin: DiagnosticValue,
) -> G2HermiteSolution:
    coefficient_a = fsum(
        (
            2.0 * left_enstrophy,
            -2.0 * right_enstrophy,
            time_step * left_derivative,
            time_step * right_derivative,
        )
    )
    coefficient_b = fsum(
        (
            -3.0 * left_enstrophy,
            3.0 * right_enstrophy,
            -2.0 * time_step * left_derivative,
            -time_step * right_derivative,
        )
    )
    coefficient_c = time_step * left_derivative
    quadratic_a = 3.0 * coefficient_a
    quadratic_b = 2.0 * coefficient_b
    quadratic_c = coefficient_c
    if not all(isfinite(value) for value in (quadratic_a, quadratic_b, quadratic_c)):
        raise ValueError("Hermite derivative coefficients are nonfinite")
    coefficient_tolerance = (
        HERMITE_ROUNDOFF_FACTOR
        * float_info.epsilon
        * max(
            abs(quadratic_a),
            abs(quadratic_b),
            abs(quadratic_c),
            time_step * derivative_margin,
        )
    )
    roots: tuple[DiagnosticValue, ...]
    if abs(quadratic_a) <= coefficient_tolerance:
        if abs(quadratic_b) <= coefficient_tolerance:
            raise ValueError("Hermite derivative is degenerate")
        roots = (-quadratic_c / quadratic_b,)
    else:
        discriminant = quadratic_b * quadratic_b - 4.0 * quadratic_a * quadratic_c
        discriminant_tolerance = (
            HERMITE_ROUNDOFF_FACTOR
            * float_info.epsilon
            * max(
                quadratic_b * quadratic_b,
                abs(4.0 * quadratic_a * quadratic_c),
                (time_step * derivative_margin) ** 2,
            )
        )
        if not isfinite(discriminant) or discriminant <= discriminant_tolerance:
            raise ValueError("Hermite derivative discriminant is ambiguous")
        q_value = -(quadratic_b + copysign(sqrt(discriminant), quadratic_b)) / 2.0
        if not isfinite(q_value) or abs(q_value) <= coefficient_tolerance / 2.0:
            raise ValueError("Hermite stable quadratic quotient is ambiguous")
        roots = (q_value / quadratic_a, quadratic_c / q_value)
    root_tolerance = HERMITE_ROUNDOFF_FACTOR * float_info.epsilon
    if len(roots) == 2 and abs(roots[0] - roots[1]) <= root_tolerance:
        raise ValueError("Hermite derivative roots are tied")
    if any(not isfinite(root) for root in roots):
        raise ValueError("Hermite derivative root is nonfinite")
    if any(abs(root) <= root_tolerance or abs(root - 1.0) <= root_tolerance for root in roots):
        raise ValueError("Hermite derivative root is in an endpoint margin")
    interior_roots = tuple(root for root in roots if root_tolerance < root < 1.0 - root_tolerance)
    if len(interior_roots) != 1:
        raise ValueError("Hermite derivative does not have exactly one interior root")
    root = interior_roots[0]
    second_derivative = 2.0 * quadratic_a * root + quadratic_b
    curvature_margin = (
        HERMITE_ROUNDOFF_FACTOR
        * float_info.epsilon
        * max(
            abs(2.0 * quadratic_a * root),
            abs(quadratic_b),
            time_step * derivative_margin,
        )
    )
    if second_derivative >= -curvature_margin:
        raise ValueError("Hermite event is not a strict maximum")
    peak_enstrophy = _hermite_value(
        left_enstrophy,
        right_enstrophy,
        left_derivative,
        right_derivative,
        time_step,
        root,
    )
    if not isfinite(peak_enstrophy):
        raise ValueError("Hermite event is nonfinite")
    enstrophy_margin = (
        HERMITE_ROUNDOFF_FACTOR
        * float_info.epsilon
        * max(
            1.0,
            abs(peak_enstrophy),
            abs(left_enstrophy),
            abs(right_enstrophy),
        )
    )
    if peak_enstrophy - max(left_enstrophy, right_enstrophy) <= enstrophy_margin:
        raise ValueError("Hermite event does not dominate both bracket endpoints")
    return G2HermiteSolution(
        root=root,
        peak_enstrophy=peak_enstrophy,
        second_derivative=second_derivative,
    )


def select_hermite_peak_event(
    samples: Sequence[G2PeakSeriesPoint],
    time_step: TimeStep,
) -> G2HermitePeakEvent:
    if len(samples) < 4:
        raise ValueError("peak event requires at least four ordered samples")
    if tuple(sample.step_index for sample in samples) != tuple(
        range(samples[0].step_index, samples[0].step_index + len(samples))
    ):
        raise ValueError("peak samples must have contiguous indices")
    for sample in samples:
        if sample.physical_time != sample.step_index * time_step:
            raise ValueError("peak sample time does not match its native step")
    derivatives = tuple(sample.enstrophy_derivative for sample in samples)
    first_index = next(
        (
            index
            for index in range(len(samples) - 1)
            if samples[index].physical_time >= EVENT_SEARCH_START
            and derivatives[index] > 0.0
            and derivatives[index + 1] <= 0.0
        ),
        None,
    )
    if first_index is None:
        raise ValueError("no first positive-to-nonpositive derivative bracket")
    if first_index == 0 or first_index + 2 >= len(samples):
        raise ValueError("first derivative bracket lacks persistence samples")
    scale = max(
        max(abs(sample.stretching) for sample in samples),
        max(VISCOSITY * sample.palinstrophy for sample in samples),
        max(sample.enstrophy / T_POST for sample in samples),
    )
    derivative_margin = DERIVATIVE_MARGIN_FACTOR * scale
    persistence = (
        derivatives[first_index - 1] >= derivative_margin,
        derivatives[first_index] >= derivative_margin,
        derivatives[first_index + 1] <= -derivative_margin,
        derivatives[first_index + 2] <= -derivative_margin,
    )
    if not all(persistence):
        raise ValueError("first derivative bracket fails the frozen persistence margin")
    left = samples[first_index]
    right = samples[first_index + 1]
    if right.physical_time > EVENT_BRACKET_RIGHT_CEILING:
        raise ValueError("peak bracket leaves less than the frozen decay window")
    solution = solve_hermite_peak(
        left.enstrophy,
        right.enstrophy,
        left.enstrophy_derivative,
        right.enstrophy_derivative,
        time_step,
        derivative_margin,
    )
    peak_time = left.physical_time + time_step * solution.root
    return G2HermitePeakEvent(
        left_index=left.step_index,
        right_index=right.step_index,
        derivative_margin=derivative_margin,
        root=solution.root,
        peak_time=peak_time,
        peak_enstrophy=solution.peak_enstrophy,
        second_derivative=solution.second_derivative,
    )


def temporal_order_or_floor(
    values: tuple[DiagnosticValue, DiagnosticValue, DiagnosticValue],
    roundoff_floor: DiagnosticValue,
) -> GatePassedFlag:
    difference_01 = abs(values[0] - values[1])
    difference_12 = abs(values[1] - values[2])
    return bool(
        (difference_01 <= roundoff_floor and difference_12 <= roundoff_floor)
        or (
            difference_01 > roundoff_floor
            and difference_12 <= difference_01 / 2.0**TEMPORAL_ORDER_MINIMUM
        )
    )


def build_refinement_row(
    observable: RunId,
    kind: G2ObservableKind,
    values: G2RefinementValues,
) -> G2RefinementRow:
    components = _refinement_components(kind, values)
    return G2RefinementRow(
        observable=observable,
        kind=kind,
        values=values,
        roundoff_floor=components[0],
        temporal_difference=components[1],
        spatial_difference=components[2],
        uncertainty=components[3],
        n48_order_or_floor_passed=components[4],
        n96_order_or_floor_passed=components[5],
        refinement_ceiling_passed=components[6],
        passed=components[7],
    )


def _refinement_components(
    kind: G2ObservableKind,
    values: G2RefinementValues,
) -> tuple[
    DiagnosticValue,
    DiagnosticValue,
    DiagnosticValue,
    DiagnosticValue,
    GatePassedFlag,
    GatePassedFlag,
    GatePassedFlag,
    GatePassedFlag,
]:
    canonical = values.canonical()
    roundoff_floor = 256.0 * float_info.epsilon * max(1.0, *(abs(value) for value in canonical))
    temporal_difference = max(
        abs(values.n48_h2 - values.n48_h1),
        abs(values.n96_h2 - values.n96_h1),
    )
    spatial_difference = max(
        abs(values.n96_h1 - values.n48_h1),
        abs(values.n96_h2 - values.n48_h2),
    )
    uncertainty = temporal_difference + spatial_difference + roundoff_floor
    skips_order = kind in ("chi", "collocation")
    n48_order_passed = skips_order or temporal_order_or_floor(
        (values.n48_h0, values.n48_h1, values.n48_h2), roundoff_floor
    )
    n96_order_passed = skips_order or temporal_order_or_floor(
        (values.n96_h0, values.n96_h1, values.n96_h2), roundoff_floor
    )
    if kind in ("chi", "collocation"):
        refinement_passed = (
            spatial_difference <= CHI_SPATIAL_ABSOLUTE_CEILING
            and temporal_difference <= CHI_TEMPORAL_ABSOLUTE_CEILING
        )
    elif kind == "peak_time":
        uncertainty += configuration_by_id("n96-h2").time_step
        refinement_passed = uncertainty <= 0.0005
    else:
        reference_scale = max(abs(values.n96_h2), roundoff_floor)
        refinement_passed = (
            spatial_difference / reference_scale <= SPATIAL_RELATIVE_CEILING
            and temporal_difference / reference_scale <= TEMPORAL_RELATIVE_CEILING
        )
    return (
        roundoff_floor,
        temporal_difference,
        spatial_difference,
        uncertainty,
        n48_order_passed,
        n96_order_passed,
        refinement_passed,
        n48_order_passed and n96_order_passed and refinement_passed,
    )


def _peak_mode(
    mode_numbers: WaveNumberField,
    density: np.ndarray[tuple[int, int, int], np.dtype[np.float64]],
) -> FourierMode:
    maximum = float(np.max(density))
    candidates: list[tuple[FourierMode, StepIndex]] = []
    for raw_index in np.argwhere(density == maximum):
        index = tuple(int(component) for component in raw_index)
        mode: FourierMode = (
            int(mode_numbers[0][index]),
            int(mode_numbers[1][index]),
            int(mode_numbers[2][index]),
        )
        candidates.append((mode, sum(component**2 for component in mode)))
    return min(candidates, key=lambda candidate: (-candidate[1], candidate[0]))[0]


def compute_modal_tail_summary(
    operators: SpectralOperators,
    state: FourierVelocityField,
) -> G2ModalTailSummary:
    projected = operators.project(state)
    vorticity_hat = operators.curl_hat(projected)
    enstrophy_density = np.asarray(
        0.5 * operators.volume * np.sum(np.abs(vorticity_hat) ** 2, axis=0),
        dtype=np.float64,
    )
    palinstrophy_density = np.asarray(
        operators.volume
        * operators.wave_number_squared
        * np.sum(np.abs(vorticity_hat) ** 2, axis=0),
        dtype=np.float64,
    )
    return modal_tail_summary_from_density(
        operators.grid_size,
        operators.mode_numbers,
        enstrophy_density,
        palinstrophy_density,
    )


def modal_tail_summary_from_density(
    grid_size: GridSize,
    mode_numbers: WaveNumberField,
    enstrophy_density: np.ndarray[tuple[int, int, int], np.dtype[np.float64]],
    palinstrophy_density: np.ndarray[tuple[int, int, int], np.dtype[np.float64]],
) -> G2ModalTailSummary:
    enstrophy_total = float(np.sum(enstrophy_density))
    palinstrophy_total = float(np.sum(palinstrophy_density))
    if not isfinite(enstrophy_total) or not isfinite(palinstrophy_total):
        raise ValueError("modal totals must be finite")
    if enstrophy_total <= 0.0 or palinstrophy_total <= 0.0:
        raise ValueError("modal totals must be positive")
    maximum_mode = (grid_size - 1) // 3
    radius_squared = np.sum(mode_numbers**2, axis=0)
    maximum_axis = np.max(np.abs(mode_numbers), axis=0)
    radial_mask = 25.0 * radius_squared >= 16.0 * maximum_mode**2
    exterior_mask = radius_squared > maximum_mode**2
    buffer_mask = maximum_axis >= (12 if grid_size == 48 else 25)
    common_outer_mask = maximum_axis > 15
    radial = float(np.sum(enstrophy_density[radial_mask]) / enstrophy_total)
    exterior = float(np.sum(enstrophy_density[exterior_mask]) / enstrophy_total)
    buffer_enstrophy = float(np.sum(enstrophy_density[buffer_mask]) / enstrophy_total)
    buffer_palinstrophy = float(np.sum(palinstrophy_density[buffer_mask]) / palinstrophy_total)
    common_outer_enstrophy = (
        float(np.sum(enstrophy_density[common_outer_mask]) / enstrophy_total)
        if grid_size == 96
        else None
    )
    common_outer_palinstrophy = (
        float(np.sum(palinstrophy_density[common_outer_mask]) / palinstrophy_total)
        if grid_size == 96
        else None
    )
    peak_enstrophy_mode = _peak_mode(mode_numbers, enstrophy_density)
    peak_palinstrophy_mode = _peak_mode(mode_numbers, palinstrophy_density)
    interiority = (
        sum(component**2 for component in peak_enstrophy_mode) < maximum_mode**2
        and sum(component**2 for component in peak_palinstrophy_mode) < maximum_mode**2
    )
    tail_passed = (
        buffer_enstrophy <= (1.0e-4 if grid_size == 48 else 1.0e-8)
        and buffer_palinstrophy <= (1.0e-3 if grid_size == 48 else 1.0e-7)
        and (
            grid_size == 48
            or (
                common_outer_enstrophy is not None
                and common_outer_enstrophy <= 1.0e-4
                and common_outer_palinstrophy is not None
                and common_outer_palinstrophy <= 1.0e-3
            )
        )
    )
    return G2ModalTailSummary(
        grid_size=grid_size,
        radial_tail_enstrophy_fraction=radial,
        exterior_ball_enstrophy_fraction=exterior,
        buffer_enstrophy_fraction=buffer_enstrophy,
        buffer_palinstrophy_fraction=buffer_palinstrophy,
        common_outer_enstrophy_fraction=common_outer_enstrophy,
        common_outer_palinstrophy_fraction=common_outer_palinstrophy,
        peak_enstrophy_mode=peak_enstrophy_mode,
        peak_palinstrophy_mode=peak_palinstrophy_mode,
        modal_interiority_passed=interiority,
        passed=interiority and tail_passed,
    )


def transfer_projected_n48_to_n96(
    source: G2OptimizerFourierField,
) -> G2OptimizerFourierField:
    source_array = source.as_array()
    if source_array.shape != (3, 48, 48, 48):
        raise ValueError("post-horizon transfer source must have shape (3,48,48,48)")
    source_modes = np.fft.fftfreq(48, d=1.0 / 48).astype(np.int64)
    target_modes = np.fft.fftfreq(96, d=1.0 / 96).astype(np.int64)
    target_lookup = {int(mode): index for index, mode in enumerate(target_modes)}
    target = np.zeros((3, 96, 96, 96), dtype=STATE_DTYPE, order="C")
    source_active = np.flatnonzero(np.abs(source_modes) <= 15)
    target_active = np.asarray(
        [target_lookup[int(source_modes[index])] for index in source_active],
        dtype=np.int64,
    )
    target[np.ix_(np.arange(3), target_active, target_active, target_active)] = source_array[
        np.ix_(np.arange(3), source_active, source_active, source_active)
    ]
    embedded = target[np.ix_(np.arange(3), target_active, target_active, target_active)]
    original = source_array[np.ix_(np.arange(3), source_active, source_active, source_active)]
    if embedded.tobytes(order="C") != original.tobytes(order="C"):
        raise RuntimeError("post-horizon transfer changed an embedded coefficient")
    target_support = np.zeros((96, 96, 96), dtype=np.bool_)
    target_support[np.ix_(target_active, target_active, target_active)] = True
    if np.count_nonzero(target[:, ~target_support]):
        raise RuntimeError("post-horizon transfer introduced new-mode mass")
    return freeze_optimizer_fourier_field(target)


def shared_state_comparison(
    n48_h2: G2OptimizerFourierField,
    n96_h1: G2OptimizerFourierField,
    n96_h2: G2OptimizerFourierField,
) -> G2SharedStateComparison:
    operators_48 = SpectralOperators(configuration_by_id("n48-h2").integration_config())
    operators_96 = SpectralOperators(configuration_by_id("n96-h2").integration_config())
    omega_48 = operators_48.curl_hat(n48_h2.as_array())
    omega_96_h1 = operators_96.curl_hat(n96_h1.as_array())
    omega_96_h2 = operators_96.curl_hat(n96_h2.as_array())
    modes_48 = operators_48.mode_numbers[0, :, 0, 0].astype(np.int64)
    modes_96 = operators_96.mode_numbers[0, :, 0, 0].astype(np.int64)
    lookup_96 = {int(mode): index for index, mode in enumerate(modes_96)}
    indices_48 = np.asarray([index for index, mode in enumerate(modes_48) if abs(mode) <= 15])
    indices_96 = np.asarray([lookup_96[int(modes_48[index])] for index in indices_48])
    shared_48 = omega_48[np.ix_(np.arange(3), indices_48, indices_48, indices_48)]
    shared_96 = omega_96_h2[np.ix_(np.arange(3), indices_96, indices_96, indices_96)]
    spatial_core = float(
        sqrt(
            np.sum(np.abs(shared_96 - shared_48) ** 2)
            / max(float(np.sum(np.abs(shared_96) ** 2)), DENOMINATOR_FLOOR)
        )
    )
    strict_96 = operators_96.dealias_mask
    temporal_core = float(
        sqrt(
            np.sum(np.abs(omega_96_h2[:, strict_96] - omega_96_h1[:, strict_96]) ** 2)
            / max(float(np.sum(np.abs(omega_96_h2[:, strict_96]) ** 2)), DENOMINATOR_FLOOR)
        )
    )
    enstrophy_48 = 0.5 * operators_48.energy_inner_product(omega_48, omega_48)
    enstrophy_96_h1 = 0.5 * operators_96.energy_inner_product(omega_96_h1, omega_96_h1)
    enstrophy_96_h2 = 0.5 * operators_96.energy_inner_product(omega_96_h2, omega_96_h2)
    spatial_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_48)
    temporal_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_96_h1)
    passed = all(
        value <= SHARED_STATE_CEILING
        for value in (spatial_core, temporal_core, spatial_enstrophy, temporal_enstrophy)
    )
    return G2SharedStateComparison(
        spatial_core_relative_error=spatial_core,
        temporal_core_relative_error=temporal_core,
        spatial_enstrophy_relative_error=spatial_enstrophy,
        temporal_enstrophy_relative_error=temporal_enstrophy,
        passed=passed,
    )


def authoritative_field_hash(field: G2OptimizerFourierField) -> Sha256Digest:
    return sha256(field.to_bytes()).hexdigest()


def artifact_layout(configuration_id: RunId) -> G2ArtifactLayout:
    configuration = configuration_by_id(configuration_id)
    mode_count = 2 * configuration.maximum_complete_ball_mode + 1
    bytes_per_state = 3 * mode_count**3 * np.dtype("<c16").itemsize
    return G2ArtifactLayout(
        configuration_id=configuration_id,
        native_ledger_name="native-ledger.jsonl",
        balance_prefix_name="balance-prefixes.jsonl",
        state_file_name="states.bin",
        manifest_name="run-manifest.json",
        state_dtype="<c16",
        state_order="C",
        state_shape=(3, mode_count, mode_count, mode_count),
        bytes_per_state=bytes_per_state,
        completed_state_count=COMMON_STATE_COUNT,
        completed_state_bytes=COMMON_STATE_COUNT * bytes_per_state,
    )


def resource_preflight_from_measurements(
    available_disk_bytes: StepIndex,
    available_memory_bytes: StepIndex,
    prespawn_process_tree_rss_bytes: StepIndex,
    requested_workers: StepIndex,
    effective_workers: StepIndex,
) -> G2ResourcePreflight:
    passed = (
        available_disk_bytes >= 64 * 2**30
        and available_memory_bytes >= 64 * 2**30
        and prespawn_process_tree_rss_bytes <= 16 * 2**30
        and 1 <= requested_workers <= 6
        and 1 <= effective_workers <= requested_workers
        and effective_workers <= 6
    )
    return G2ResourcePreflight(
        available_disk_bytes=available_disk_bytes,
        available_memory_bytes=available_memory_bytes,
        prespawn_process_tree_rss_bytes=prespawn_process_tree_rss_bytes,
        requested_workers=requested_workers,
        effective_workers=effective_workers,
        passed=passed,
    )


class G2PostHorizonDiagnosticSample(_StrictFrozenModel):
    configuration_id: RunId
    role: G2PostHorizonRole
    step_index: StepIndex
    physical_time: PhysicalTime
    retained_state_sha256: Sha256Digest | None
    kinetic_energy: KineticEnergy
    enstrophy: Enstrophy
    helicity: Helicity
    palinstrophy: Palinstrophy
    signed_stretching: VortexStretching
    positive_stretching: DiagnosticValue
    negative_stretching: DiagnosticValue
    absolute_stretching: DiagnosticValue
    strain_frobenius_maximum: DiagnosticValue
    chi_magnitude: DiagnosticValue | None
    chi_cancellation: DiagnosticValue | None
    chi_stretch: DiagnosticValue | None
    kinetic_derivative_fourier: KineticEnergyDerivative
    kinetic_derivative_direct: KineticEnergyDerivative
    enstrophy_derivative_fourier: EnstrophyProduction
    enstrophy_derivative_direct: EnstrophyProduction
    kinetic_derivative_relative_error: G2OptimizerRelativeError
    enstrophy_derivative_relative_error: G2OptimizerRelativeError
    stretching_reconstruction_relative_error: G2OptimizerRelativeError
    chi_product_relative_error: G2OptimizerRelativeError | None
    projection_relative_error: InvariantError
    hermitian_relative_error: InvariantError
    divergence_relative_error: InvariantError
    zero_mean_maximum: InvariantError
    outside_dealias_mask_maximum: InvariantError
    rk_stage_cfl_values: G2RkStageCflValues | None
    terminal_cfl: CflNumber | None
    maximum_stage_cfl: CflNumber
    lu_doering_ratio: LuDoeringRatio | None
    tail: G2ModalTailSummary
    structure_passed: GatePassedFlag
    pointwise_identities_passed: GatePassedFlag
    chi_reconstruction_passed: GatePassedFlag
    cfl_passed: GatePassedFlag
    lu_doering_passed: GatePassedFlag
    resolution_passed: GatePassedFlag

    @model_validator(mode="after")
    def diagnostic_is_reconstructed(self) -> Self:
        configuration = configuration_by_id(self.configuration_id)
        retained = self.step_index % configuration.common_state_stride == 0
        cfl_evidence_is_valid = (
            self.rk_stage_cfl_values is None
            and self.terminal_cfl is None
            and self.maximum_stage_cfl == 0.0
            if self.step_index == 0
            else self.rk_stage_cfl_values is not None
            and self.terminal_cfl is not None
            and self.maximum_stage_cfl == max(*self.rk_stage_cfl_values, self.terminal_cfl)
        )
        kinetic_direct = -2.0 * VISCOSITY * self.enstrophy
        enstrophy_direct = self.signed_stretching - VISCOSITY * self.palinstrophy
        absolute_error = _relative_error(
            self.absolute_stretching,
            self.positive_stretching + self.negative_stretching,
        )
        signed_error = _relative_error(
            self.signed_stretching,
            self.positive_stretching - self.negative_stretching,
        )
        strain_denominator = 2.0 * self.enstrophy * self.strain_frobenius_maximum
        expected_chi_magnitude = (
            self.absolute_stretching / strain_denominator if strain_denominator > 0.0 else None
        )
        expected_chi_cancellation = (
            self.signed_stretching / self.absolute_stretching
            if self.absolute_stretching > 0.0
            else None
        )
        expected_chi_stretch = (
            self.signed_stretching / strain_denominator if strain_denominator > 0.0 else None
        )
        product_error = (
            _relative_error(
                self.chi_stretch,
                self.chi_magnitude * self.chi_cancellation,
            )
            if self.chi_stretch is not None
            and self.chi_magnitude is not None
            and self.chi_cancellation is not None
            else None
        )
        structure = (
            self.zero_mean_maximum == 0.0
            and self.outside_dealias_mask_maximum == 0.0
            and self.projection_relative_error <= 1.0e-12
            and self.hermitian_relative_error <= 1.0e-12
            and self.divergence_relative_error <= 1.0e-12
        )
        kinetic_error = abs(self.kinetic_derivative_fourier - kinetic_direct) / max(
            abs(self.kinetic_derivative_fourier),
            abs(kinetic_direct),
            1.0e-14 * self.kinetic_energy / T_POST,
        )
        enstrophy_error = abs(self.enstrophy_derivative_fourier - enstrophy_direct) / max(
            abs(self.enstrophy_derivative_fourier),
            abs(self.signed_stretching),
            VISCOSITY * self.palinstrophy,
            1.0e-14 * self.enstrophy / T_POST,
        )
        identities = (
            self.kinetic_derivative_direct == kinetic_direct
            and self.enstrophy_derivative_direct == enstrophy_direct
            and kinetic_error <= 1.0e-10
            and enstrophy_error <= 1.0e-10
        )
        chi_passed = max(absolute_error, signed_error) <= 1.0e-12 and (
            product_error is None or product_error <= 1.0e-12
        )
        cfl_passed = self.maximum_stage_cfl <= 0.4
        lu_denominator = (
            LU_DOERING_NUMERATOR
            / (LU_DOERING_DENOMINATOR_FACTOR * pi**4 * VISCOSITY**3)
            * self.enstrophy**3
        )
        expected_lu_ratio = (
            self.enstrophy_derivative_fourier / lu_denominator if lu_denominator > 0.0 else None
        )
        lu_passed = expected_lu_ratio is not None and expected_lu_ratio <= 1.0
        resolution = (
            structure
            and identities
            and chi_passed
            and cfl_passed
            and lu_passed
            and self.tail.passed
        )
        if (
            self.physical_time != self.step_index * configuration.time_step
            or (self.retained_state_sha256 is not None) is not retained
            or not cfl_evidence_is_valid
            or self.tail.grid_size != configuration.grid_size
            or self.chi_magnitude != expected_chi_magnitude
            or self.chi_cancellation != expected_chi_cancellation
            or self.chi_stretch != expected_chi_stretch
            or self.kinetic_derivative_relative_error != kinetic_error
            or self.enstrophy_derivative_relative_error != enstrophy_error
            or self.stretching_reconstruction_relative_error != max(absolute_error, signed_error)
            or self.chi_product_relative_error != product_error
            or self.lu_doering_ratio != expected_lu_ratio
            or self.structure_passed is not structure
            or self.pointwise_identities_passed is not identities
            or self.chi_reconstruction_passed is not chi_passed
            or self.cfl_passed is not cfl_passed
            or self.lu_doering_passed is not lu_passed
            or self.resolution_passed is not resolution
        ):
            raise ValueError("post-horizon diagnostic does not reconstruct")
        return self


class G2BalancePrefix(_StrictFrozenModel):
    configuration_id: RunId
    step_index: StepIndex
    physical_time: PhysicalTime
    initial_kinetic_energy: KineticEnergy
    initial_enstrophy: Enstrophy
    kinetic_energy_change: DiagnosticValue
    integrated_kinetic_dissipation: DiagnosticValue
    enstrophy_change: DiagnosticValue
    integrated_enstrophy: DiagnosticValue
    integrated_stretching: DiagnosticValue
    integrated_palinstrophy: DiagnosticValue
    kinetic_relative_residual: BudgetResidual
    enstrophy_relative_residual: BudgetResidual
    passed: GatePassedFlag

    @model_validator(mode="after")
    def prefix_is_reconstructed(self) -> Self:
        configuration = configuration_by_id(self.configuration_id)
        kinetic_residual = abs(
            self.kinetic_energy_change + self.integrated_kinetic_dissipation
        ) / max(
            abs(self.kinetic_energy_change),
            abs(self.integrated_kinetic_dissipation),
            1.0e-14 * self.initial_kinetic_energy,
        )
        viscous = VISCOSITY * self.integrated_palinstrophy
        enstrophy_residual = abs(
            self.enstrophy_change - self.integrated_stretching + viscous
        ) / max(
            abs(self.enstrophy_change),
            abs(self.integrated_stretching),
            abs(viscous),
            1.0e-14 * self.initial_enstrophy,
        )
        passed = kinetic_residual <= 1.0e-3 and enstrophy_residual <= 1.0e-3
        if (
            self.step_index == 0
            or self.step_index % 2
            or self.physical_time != self.step_index * configuration.time_step
            or self.integrated_kinetic_dissipation != 2.0 * VISCOSITY * self.integrated_enstrophy
            or self.kinetic_relative_residual != kinetic_residual
            or self.enstrophy_relative_residual != enstrophy_residual
            or self.passed is not passed
        ):
            raise ValueError("post-horizon balance prefix does not reconstruct")
        return self


class G2RetainedState(_TransientFieldModel):
    step_index: StepIndex
    sha256: Sha256Digest
    compact_state: BinaryContent


class G2TrajectoryExecution(_StrictFrozenModel):
    envelope: G2RunEnvelope
    samples: tuple[G2PostHorizonDiagnosticSample, ...]
    balance_prefixes: tuple[G2BalancePrefix, ...]


class G2RunArtifactSink(Protocol):
    def write_sample(self, sample: G2PostHorizonDiagnosticSample) -> None: ...

    def write_state(self, state: G2RetainedState) -> None: ...

    def seal(self, execution: G2TrajectoryExecution) -> None: ...


class G2ArtifactBoundary(Protocol):
    def open_run(self, request: G2TrajectoryExecutionRequest) -> G2RunArtifactSink: ...


type G2IntegratorFactory = Callable[
    [FixedStepIntegrationConfig],
    FixedStepIntegratingFactorRK4,
]


class _InMemoryRunSink:
    def __init__(self) -> None:
        self.samples: list[G2PostHorizonDiagnosticSample] = []
        self.states: list[G2RetainedState] = []
        self.execution: G2TrajectoryExecution | None = None

    def write_sample(self, sample: G2PostHorizonDiagnosticSample) -> None:
        self.samples.append(sample)

    def write_state(self, state: G2RetainedState) -> None:
        self.states.append(state)

    def seal(self, execution: G2TrajectoryExecution) -> None:
        if self.execution is not None:
            raise RuntimeError("in-memory run was already sealed")
        self.execution = execution


class G2InMemoryArtifactBoundary:
    def __init__(self) -> None:
        self.runs: dict[RunId, _InMemoryRunSink] = {}

    def open_run(self, request: G2TrajectoryExecutionRequest) -> G2RunArtifactSink:
        if request.run_id in self.runs:
            raise FileExistsError("post-horizon run already exists")
        sink = _InMemoryRunSink()
        self.runs[request.run_id] = sink
        return sink


def run_digest_from_payload(payload: G2RunManifestPayload) -> Sha256Digest:
    digest = sha256(payload.model_dump_json().encode("utf-8"))
    for item in payload.files:
        digest.update(item.sha256.encode("ascii"))
    return digest.hexdigest()


def attempt_marker_digest(marker: G2AttemptMarker) -> Sha256Digest:
    return sha256(marker.model_dump_json().encode("utf-8") + b"\n").hexdigest()


def _sha256_file(path: EvidenceDirectory) -> Sha256Digest:
    digest = sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def campaign_tree_digest(payload: G2CampaignArtifactIndexPayload) -> Sha256Digest:
    digest = sha256(payload.model_dump_json().encode("utf-8"))
    for entry in payload.entries:
        digest.update(entry.path.encode("utf-8"))
        digest.update(str(entry.byte_count).encode("ascii"))
        digest.update(entry.sha256.encode("ascii"))
    return digest.hexdigest()


def _campaign_tree_entries(checkpoint: EvidenceDirectory) -> tuple[G2ArtifactTreeEntry, ...]:
    entries: list[G2ArtifactTreeEntry] = []
    for child in sorted(checkpoint.rglob("*")):
        if child.is_symlink():
            raise RuntimeError("campaign artifact tree contains a symlink")
        if child.is_dir():
            continue
        relative = str(child.relative_to(checkpoint))
        if relative == ARTIFACT_INDEX_NAME:
            continue
        entries.append(
            G2ArtifactTreeEntry(
                path=relative,
                byte_count=child.stat().st_size,
                sha256=_sha256_file(child),
            )
        )
    return tuple(entries)


def _write_campaign_artifact_index(
    checkpoint: EvidenceDirectory,
    attempt_marker_sha256: Sha256Digest,
) -> G2CampaignArtifactIndex:
    report_path = checkpoint / CAMPAIGN_REPORT_NAME
    payload = G2CampaignArtifactIndexPayload(
        schema_version="g2-post-horizon-artifact-index-v1",
        attempt_marker_sha256=attempt_marker_sha256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        campaign_report_sha256=_sha256_file(report_path),
        entries=_campaign_tree_entries(checkpoint),
    )
    index = G2CampaignArtifactIndex(payload=payload, tree_sha256=campaign_tree_digest(payload))
    _write_fsynced(
        checkpoint / ARTIFACT_INDEX_NAME,
        index.model_dump_json().encode("utf-8") + b"\n",
    )
    return index


def load_campaign_artifact_index(checkpoint: EvidenceDirectory) -> G2CampaignArtifactIndex:
    path = checkpoint / ARTIFACT_INDEX_NAME
    index = G2CampaignArtifactIndex.model_validate_json(path.read_bytes(), strict=True)
    if (
        index.payload.entries != _campaign_tree_entries(checkpoint)
        or index.payload.campaign_report_sha256 != _sha256_file(checkpoint / CAMPAIGN_REPORT_NAME)
        or index.payload.attempt_marker_sha256 != _sha256_file(checkpoint / "attempt.json")
    ):
        raise RuntimeError("campaign artifact tree does not reconstruct")
    return index


def _git_output(
    repository_root: EvidenceDirectory,
    arguments: tuple[NonblankText, ...],
) -> BinaryContent:
    completed = subprocess.run(
        ("git", "-C", str(repository_root), *arguments),
        check=True,
        capture_output=True,
    )
    return completed.stdout


def capture_source_authorization(
    repository_root: EvidenceDirectory = PROJECT_ROOT,
) -> G2SourceAuthorization:
    load_frozen_g2_post_horizon_protocol(
        repository_root / "research/g2-post-horizon-frozen-config.json"
    )
    head_commit = _git_output(repository_root, ("rev-parse", "HEAD")).decode("ascii").strip()
    status = _git_output(
        repository_root,
        ("status", "--porcelain=v1", "-z", "--untracked-files=all"),
    )
    if status:
        raise RuntimeError("production authorization requires a clean committed HEAD")
    source_paths: tuple[G2AuthorizedSourcePath, ...] = (
        "pyproject.toml",
        "research/g2-post-horizon-frozen-config.json",
        "research/g2-post-horizon-independent-seal-amendment.md",
        "research/g2-post-horizon-peak-refinement-plan.md",
        "research/g2-post-horizon-python-design.md",
        "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
        "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
        "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
        "tests/test_g2_post_horizon_independent_verifier.py",
        "tests/test_g2_post_horizon_peak_refinement.py",
        "tests/test_g2_post_horizon_e2_seal.py",
        "uv.lock",
    )
    ancestor = subprocess.run(
        (
            "git",
            "-C",
            str(repository_root),
            "merge-base",
            "--is-ancestor",
            FROZEN_BASE_COMMIT,
            "HEAD",
        ),
        check=False,
        capture_output=True,
    )
    if ancestor.returncode != 0:
        raise RuntimeError("authorized HEAD does not descend from the frozen base commit")
    _git_output(repository_root, ("ls-files", "--error-unmatch", *source_paths))
    files = tuple(
        G2AuthorizedSourceFile(
            path=source_path,
            sha256=_sha256_file(repository_root / source_path),
        )
        for source_path in source_paths
    )
    hash_by_path = {item.path: item.sha256 for item in files}
    if (
        hash_by_path["research/g2-post-horizon-frozen-config.json"] != FROZEN_CONFIG_SHA256
        or hash_by_path["research/g2-post-horizon-peak-refinement-plan.md"] != PLAN_SHA256
        or hash_by_path["research/g2-post-horizon-python-design.md"] != DESIGN_SHA256
        or hash_by_path["research/g2-post-horizon-independent-seal-amendment.md"]
        != AMENDMENT_SHA256
    ):
        raise RuntimeError("frozen configuration, plan, design, or amendment hash changed")
    return G2SourceAuthorization(
        head_commit=head_commit,
        git_status_porcelain="",
        files=files,
    )


def require_source_authorization_unchanged(
    expected: G2SourceAuthorization,
    repository_root: EvidenceDirectory = PROJECT_ROOT,
    allowed_untracked_roots: tuple[EvidenceDirectory, ...] = (),
) -> GatePassedFlag:
    require_frozen_post_horizon_environment()
    head_commit = _git_output(repository_root, ("rev-parse", "HEAD")).decode("ascii").strip()
    if head_commit != expected.head_commit:
        raise RuntimeError("authorized HEAD changed during the attempt")
    for source in expected.files:
        if _sha256_file(repository_root / source.path) != source.sha256:
            raise RuntimeError("authorized source file changed during the attempt")
    tracked_changes = subprocess.run(
        ("git", "-C", str(repository_root), "diff", "--quiet", "HEAD", "--"),
        check=False,
        capture_output=True,
    )
    if tracked_changes.returncode != 0:
        raise RuntimeError("tracked source state changed during the attempt")
    status = _git_output(
        repository_root,
        ("status", "--porcelain=v1", "-z", "--untracked-files=all"),
    )
    allowed_relative_roots: tuple[str, ...] = tuple(
        str(path.resolve().relative_to(repository_root.resolve()))
        for path in allowed_untracked_roots
        if path.resolve().is_relative_to(repository_root.resolve())
    )
    for raw_record in status.split(b"\0"):
        if not raw_record:
            continue
        record = raw_record.decode("utf-8")
        if not record.startswith("?? "):
            raise RuntimeError("committed source state changed during the attempt")
        changed_path = record[3:]
        if not any(
            changed_path == allowed or changed_path.startswith(f"{allowed}/")
            for allowed in allowed_relative_roots
        ):
            raise RuntimeError("untracked source state changed during the attempt")
    return True


def recapture_source_authorization(
    expected: G2SourceAuthorization,
    allowed_untracked_roots: tuple[EvidenceDirectory, ...] = (),
    repository_root: EvidenceDirectory = PROJECT_ROOT,
) -> G2SourceAuthorization:
    require_source_authorization_unchanged(
        expected,
        repository_root,
        allowed_untracked_roots,
    )
    return G2SourceAuthorization(
        head_commit=expected.head_commit,
        git_status_porcelain="",
        files=tuple(
            G2AuthorizedSourceFile(
                path=item.path,
                sha256=_sha256_file(repository_root / item.path),
            )
            for item in expected.files
        ),
    )


def _fsync_directory(path: EvidenceDirectory) -> None:
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_fsynced(path: EvidenceDirectory, payload: BinaryContent) -> None:
    with path.open("xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _rename_noreplace(source: EvidenceDirectory, destination: EvidenceDirectory) -> None:
    library = ctypes.CDLL(None, use_errno=True)
    try:
        renameat2 = library.renameat2
    except AttributeError as error:
        raise RuntimeError("atomic no-replace rename is unavailable") from error
    renameat2.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    )
    renameat2.restype = ctypes.c_int
    result = renameat2(
        -100,
        os.fsencode(source),
        -100,
        os.fsencode(destination),
        1,
    )
    if result == 0:
        return
    error_number = ctypes.get_errno()
    if error_number == errno.EEXIST:
        raise FileExistsError(error_number, os.strerror(error_number), destination)
    raise OSError(error_number, os.strerror(error_number), destination)


class _FilesystemRunSink:
    def __init__(
        self,
        root: EvidenceDirectory,
        request: G2TrajectoryExecutionRequest,
        resource_preflight: G2ResourcePreflight,
        attempt_marker_sha256: Sha256Digest,
        source_authorization: G2SourceAuthorization,
        published: dict[RunId, G2RunManifest],
    ) -> None:
        self._request = request
        self._resource_preflight = resource_preflight
        self._attempt_marker_sha256 = attempt_marker_sha256
        self._source_authorization = source_authorization
        self._published = published
        self._partial = root / f"{request.run_id}.partial"
        self._destination = root / request.run_id
        if (
            self._partial.exists()
            or self._partial.is_symlink()
            or self._destination.exists()
            or self._destination.is_symlink()
        ):
            raise FileExistsError("post-horizon run path already exists")
        self._partial.mkdir(mode=0o700)
        self._ledger_path = self._partial / NATIVE_LEDGER_NAME
        self._states_path = self._partial / STATE_FILE_NAME
        self._ledger_handle = self._ledger_path.open("xb")
        self._states_handle = self._states_path.open("xb")
        self._ledger_digest = sha256()
        self._states_digest = sha256()
        self._sample_hashes: list[Sha256Digest] = []
        self._state_hashes: list[Sha256Digest] = []
        self._last_sample_index: StepIndex | None = None
        self._pending_state_hash: Sha256Digest | None = None
        self._sealed = False

    def write_sample(self, sample: G2PostHorizonDiagnosticSample) -> None:
        if self._sealed:
            raise RuntimeError("post-horizon run sink is sealed")
        expected = 0 if self._last_sample_index is None else self._last_sample_index + 1
        if (
            sample.step_index != expected
            or sample.configuration_id != self._request.configuration.configuration_id
            or sample.role != self._request.role
            or self._pending_state_hash is not None
        ):
            raise ValueError("native ledger sample is missing, reordered, or misbound")
        payload = sample.model_dump_json().encode("utf-8") + b"\n"
        self._ledger_handle.write(payload)
        self._ledger_digest.update(payload)
        self._sample_hashes.append(sha256(payload[:-1]).hexdigest())
        self._last_sample_index = sample.step_index
        self._pending_state_hash = sample.retained_state_sha256

    def write_state(self, state: G2RetainedState) -> None:
        if self._sealed:
            raise RuntimeError("post-horizon run sink is sealed")
        layout = artifact_layout(self._request.configuration.configuration_id)
        if (
            self._pending_state_hash is None
            or state.step_index != self._last_sample_index
            or state.sha256 != self._pending_state_hash
            or len(state.compact_state) != layout.bytes_per_state
            or sha256(state.compact_state).hexdigest() != state.sha256
        ):
            raise ValueError("retained state is missing, reordered, or corrupt")
        self._states_handle.write(state.compact_state)
        self._states_digest.update(state.compact_state)
        self._state_hashes.append(state.sha256)
        self._pending_state_hash = None

    def seal(self, execution: G2TrajectoryExecution) -> None:
        if self._sealed:
            raise RuntimeError("post-horizon run sink was already sealed")
        self._sealed = True
        if self._pending_state_hash is not None:
            raise RuntimeError("last retained state was not written")
        expected_sample_hashes = tuple(
            sha256(sample.model_dump_json().encode("utf-8")).hexdigest()
            for sample in execution.samples
        )
        if (
            execution.envelope.run_id != self._request.run_id
            or tuple(self._sample_hashes) != expected_sample_hashes
        ):
            raise RuntimeError("execution does not match the streamed native ledger")
        for handle in (self._ledger_handle, self._states_handle):
            handle.flush()
            os.fsync(handle.fileno())
            handle.close()
        if self._ledger_digest.hexdigest() != _sha256_file(
            self._ledger_path
        ) or self._states_digest.hexdigest() != _sha256_file(self._states_path):
            raise RuntimeError("streaming and on-disk artifact digests differ")
        layout = artifact_layout(self._request.configuration.configuration_id)
        expected_state_count = sum(
            sample.retained_state_sha256 is not None for sample in execution.samples
        )
        if (
            len(self._state_hashes) != expected_state_count
            or self._states_path.stat().st_size != expected_state_count * layout.bytes_per_state
        ):
            raise RuntimeError("retained state artifact count or byte size changed")
        prefix_path = self._partial / BALANCE_PREFIX_NAME
        prefix_payload = b"".join(
            prefix.model_dump_json().encode("utf-8") + b"\n"
            for prefix in execution.balance_prefixes
        )
        _write_fsynced(prefix_path, prefix_payload)
        files = [
            G2ArtifactFileDigest(
                path=BALANCE_PREFIX_NAME,
                byte_count=prefix_path.stat().st_size,
                sha256=_sha256_file(prefix_path),
            ),
            G2ArtifactFileDigest(
                path=NATIVE_LEDGER_NAME,
                byte_count=self._ledger_path.stat().st_size,
                sha256=_sha256_file(self._ledger_path),
            ),
            G2ArtifactFileDigest(
                path=STATE_FILE_NAME,
                byte_count=self._states_path.stat().st_size,
                sha256=_sha256_file(self._states_path),
            ),
        ]
        if isinstance(execution.envelope, G2FailedPrefixRun):
            failure_path = self._partial / FAILURE_FILE_NAME
            _write_fsynced(
                failure_path,
                execution.envelope.failure.model_dump_json().encode("utf-8") + b"\n",
            )
            files.append(
                G2ArtifactFileDigest(
                    path=FAILURE_FILE_NAME,
                    byte_count=failure_path.stat().st_size,
                    sha256=_sha256_file(failure_path),
                )
            )
        ordered_files = tuple(sorted(files, key=lambda item: item.path))
        payload = G2RunManifestPayload(
            schema_version="g2-post-horizon-run-manifest-v1",
            plan_sha256=PLAN_SHA256,
            source_trajectory_diagnostic_sha256=SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256,
            attempt_marker_sha256=self._attempt_marker_sha256,
            authorized_head_commit=self._source_authorization.head_commit,
            initial_state_sha256=authoritative_field_hash(self._request.initial_state),
            run_id=self._request.run_id,
            configuration=self._request.configuration,
            role=self._request.role,
            layout=layout,
            envelope=execution.envelope,
            resource_preflight=self._resource_preflight,
            files=ordered_files,
        )
        manifest = G2RunManifest(payload=payload, run_digest=run_digest_from_payload(payload))
        manifest_path = self._partial / RUN_MANIFEST_NAME
        _write_fsynced(manifest_path, manifest.model_dump_json().encode("utf-8") + b"\n")
        loaded = validate_run_artifact_directory(self._partial)
        if loaded != manifest:
            raise RuntimeError("strict manifest reload changed the run")
        _fsync_directory(self._partial)
        _rename_noreplace(self._partial, self._destination)
        _fsync_directory(self._destination.parent)
        self._published[self._request.run_id] = manifest


class G2FilesystemArtifactBoundary:
    def __init__(
        self,
        root: EvidenceDirectory,
        resource_preflight: G2ResourcePreflight,
        attempt_marker_sha256: Sha256Digest,
        source_authorization: G2SourceAuthorization,
    ) -> None:
        if not root.is_absolute() or root.is_symlink() or not root.is_dir():
            raise ValueError("artifact root must be an existing absolute real directory")
        if not resource_preflight.passed:
            raise RuntimeError("resource preflight did not pass")
        self.root = root
        self.resource_preflight = resource_preflight
        self.attempt_marker_sha256 = attempt_marker_sha256
        self.source_authorization = source_authorization
        self.manifests: dict[RunId, G2RunManifest] = {}

    def open_run(self, request: G2TrajectoryExecutionRequest) -> G2RunArtifactSink:
        if request.run_id in self.manifests:
            raise FileExistsError("post-horizon run already exists")
        return _FilesystemRunSink(
            self.root,
            request,
            self.resource_preflight,
            self.attempt_marker_sha256,
            self.source_authorization,
            self.manifests,
        )


def validate_run_artifact_directory(path: EvidenceDirectory) -> G2RunManifest:
    if path.is_symlink() or not path.is_dir():
        raise ValueError("run artifact path must be a real directory")
    manifest_path = path / RUN_MANIFEST_NAME
    manifest = G2RunManifest.model_validate_json(manifest_path.read_bytes(), strict=True)
    expected_entries = {RUN_MANIFEST_NAME, *(item.path for item in manifest.payload.files)}
    actual_entries = {item.name for item in path.iterdir()}
    if actual_entries != expected_entries:
        raise RuntimeError("run artifact directory entry set changed")
    for item in manifest.payload.files:
        child = path / item.path
        if child.is_symlink() or not child.is_file():
            raise RuntimeError("run artifact child is not a real file")
        if child.stat().st_size != item.byte_count or _sha256_file(child) != item.sha256:
            raise RuntimeError("run artifact child size or digest changed")
    ledger_path = path / NATIVE_LEDGER_NAME
    raw_rows = ledger_path.read_bytes().splitlines(keepends=True)
    if not raw_rows or any(not row.endswith(b"\n") or row == b"\n" for row in raw_rows):
        raise RuntimeError("native ledger framing changed")
    samples = tuple(
        G2PostHorizonDiagnosticSample.model_validate_json(row[:-1], strict=True) for row in raw_rows
    )
    if tuple(sample.step_index for sample in samples) != tuple(range(len(samples))):
        raise RuntimeError("native ledger indices are not a contiguous prefix")
    if any(
        sample.configuration_id != manifest.payload.configuration.configuration_id
        or sample.role != manifest.payload.role
        for sample in samples
    ):
        raise RuntimeError("native ledger is not bound to its manifest")
    prefix_path = path / BALANCE_PREFIX_NAME
    prefix_rows = prefix_path.read_bytes().splitlines(keepends=True)
    if any(not row.endswith(b"\n") or row == b"\n" for row in prefix_rows):
        raise RuntimeError("balance-prefix ledger framing changed")
    prefixes = tuple(
        G2BalancePrefix.model_validate_json(row[:-1], strict=True) for row in prefix_rows
    )
    reconstructed_prefixes = build_balance_prefixes(manifest.payload.configuration, samples)
    if prefixes != reconstructed_prefixes:
        raise RuntimeError("durable Simpson prefixes do not reconstruct")
    envelope = manifest.payload.envelope
    expected_sample_count = (
        envelope.sample_count
        if isinstance(envelope, G2CompletedRun)
        else envelope.last_valid_index + 1
    )
    retained_hashes = tuple(
        sample.retained_state_sha256
        for sample in samples
        if sample.retained_state_sha256 is not None
    )
    state_file = path / STATE_FILE_NAME
    bytes_per_state = manifest.payload.layout.bytes_per_state
    if (
        len(samples) != expected_sample_count
        or state_file.stat().st_size != len(retained_hashes) * bytes_per_state
    ):
        raise RuntimeError("run artifact row or retained-state count changed")
    with state_file.open("rb") as handle:
        configuration = manifest.payload.configuration
        operators = SpectralOperators(configuration.integration_config())
        retained_samples = tuple(
            sample for sample in samples if sample.retained_state_sha256 is not None
        )
        for sample, expected_hash in zip(retained_samples, retained_hashes, strict=True):
            payload = handle.read(bytes_per_state)
            if len(payload) != bytes_per_state or sha256(payload).hexdigest() != expected_hash:
                raise RuntimeError("retained-state content hash changed")
            state = _inflate_compact_strict_state(payload, configuration, operators)
            if (
                sample.step_index == 0
                and authoritative_field_hash(freeze_optimizer_fourier_field(state))
                != manifest.payload.initial_state_sha256
            ):
                raise RuntimeError("retained initial state does not match its authority hash")
            request = G2TrajectoryExecutionRequest(
                run_id=manifest.payload.run_id,
                configuration=configuration,
                role=manifest.payload.role,
                initial_state=freeze_optimizer_fourier_field(state),
            )
            reconstructed_sample, reconstructed_state = compute_post_horizon_diagnostic(
                request,
                operators,
                state,
                sample.step_index,
                sample.rk_stage_cfl_values,
                sample.terminal_cfl,
            )
            if (
                reconstructed_state is None
                or reconstructed_state.compact_state != payload
                or reconstructed_sample != sample
            ):
                raise RuntimeError("retained-state diagnostics do not reconstruct")
        if handle.read(1):
            raise RuntimeError("retained-state artifact has trailing bytes")
    if isinstance(envelope, G2FailedPrefixRun):
        failure = G2FailureMetadata.model_validate_json(
            (path / FAILURE_FILE_NAME).read_bytes(), strict=True
        )
        if failure != envelope.failure:
            raise RuntimeError("failure artifact does not match the envelope")
    else:
        reconstructed_resolution = all(sample.resolution_passed for sample in samples) and all(
            prefix.passed for prefix in prefixes
        )
        if (
            envelope.balance_prefix_count != len(prefixes)
            or envelope.resolution_passed is not reconstructed_resolution
        ):
            raise RuntimeError("completed-run resolution does not reconstruct")
    return manifest


def _field_is_finite(state: FourierVelocityField) -> GatePassedFlag:
    return bool(np.all(np.isfinite(state.real)) and np.all(np.isfinite(state.imag)))


def _state_structure_passed(
    operators: SpectralOperators,
    state: FourierVelocityField,
) -> GatePassedFlag:
    projected = operators.project(state)
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(state)
    return bool(
        np.count_nonzero(state[:, 0, 0, 0]) == 0
        and np.count_nonzero(state[:, ~operators.dealias_mask]) == 0
        and float(np.linalg.norm(projected - state))
        / max(float(np.linalg.norm(state)), DENOMINATOR_FLOOR)
        <= 1.0e-12
        and _hermitian_relative_error(state) <= 1.0e-12
        and float(divergence_numerator) / max(float(divergence_denominator), DENOMINATOR_FLOOR)
        <= 1.0e-12
    )


def _hermitian_relative_error(state: FourierVelocityField) -> InvariantError:
    grid_size = state.shape[-1]
    negative = (-np.arange(grid_size)) % grid_size
    partner = np.conj(state[:, negative][:, :, negative][:, :, :, negative])
    return float(np.linalg.norm(state - partner)) / max(
        float(np.linalg.norm(state)),
        DENOMINATOR_FLOOR,
    )


def compact_strict_state(
    operators: SpectralOperators,
    state: FourierVelocityField,
) -> G2RetainedState:
    maximum_mode = (operators.grid_size - 1) // 3
    signed_modes = tuple(range(-maximum_mode, maximum_mode + 1))
    mode_axis = operators.mode_numbers[0, :, 0, 0].astype(np.int64)
    lookup = {int(mode): index for index, mode in enumerate(mode_axis)}
    indices = np.asarray([lookup[mode] for mode in signed_modes], dtype=np.int64)
    compact = np.ascontiguousarray(
        state[np.ix_(np.arange(3), indices, indices, indices)],
        dtype=np.dtype("<c16"),
    )
    payload = compact.tobytes(order="C")
    return G2RetainedState(step_index=0, sha256=sha256(payload).hexdigest(), compact_state=payload)


def _inflate_compact_strict_state(
    payload: BinaryContent,
    configuration: G2NumericalConfiguration,
    operators: SpectralOperators,
) -> FourierVelocityField:
    layout = artifact_layout(configuration.configuration_id)
    if len(payload) != layout.bytes_per_state:
        raise ValueError("compact retained-state byte count changed")
    compact = np.frombuffer(payload, dtype=STATE_DTYPE).reshape(layout.state_shape)
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    maximum_mode = configuration.maximum_complete_ball_mode
    signed_modes = tuple(range(-maximum_mode, maximum_mode + 1))
    mode_axis = operators.mode_numbers[0, :, 0, 0].astype(np.int64)
    lookup = {int(mode): index for index, mode in enumerate(mode_axis)}
    indices = np.asarray([lookup[mode] for mode in signed_modes], dtype=np.int64)
    state[np.ix_(np.arange(3), indices, indices, indices)] = compact
    return state


def compute_post_horizon_diagnostic(
    request: G2TrajectoryExecutionRequest,
    operators: SpectralOperators,
    state: FourierVelocityField,
    step_index: StepIndex,
    rk_stage_cfl_values: G2RkStageCflValues | None,
    terminal_cfl: CflNumber | None,
) -> tuple[G2PostHorizonDiagnosticSample, G2RetainedState | None]:
    if operators.grid_size != request.configuration.grid_size:
        raise ValueError("diagnostic operator does not match the run configuration")
    if not _field_is_finite(state):
        raise FloatingPointError("nonfinite post-horizon endpoint")
    maximum_stage_cfl = (
        0.0
        if rk_stage_cfl_values is None and terminal_cfl is None
        else max(*(rk_stage_cfl_values or ()), terminal_cfl or 0.0)
    )
    projected = operators.project(state)
    vorticity_hat = operators.curl_hat(projected)
    rhs_hat = operators.rhs_hat(projected)
    vorticity_rhs_hat = operators.curl_hat(rhs_hat)
    vorticity = operators.inverse_real(vorticity_hat)
    velocity_gradient = np.stack(
        [
            operators.inverse_real(
                np.asarray(1j * operators.wave_numbers[axis] * projected, dtype=np.complex128)
            )
            for axis in range(3)
        ],
        axis=1,
    )
    strain = 0.5 * (velocity_gradient + np.swapaxes(velocity_gradient, 0, 1))
    stretching_density = np.einsum("i...,j...,ij...->...", vorticity, vorticity, strain)
    positive_stretching = float(operators.volume * np.mean(np.maximum(stretching_density, 0.0)))
    negative_stretching = float(operators.volume * np.mean(np.maximum(-stretching_density, 0.0)))
    absolute_stretching = positive_stretching + negative_stretching
    signed_stretching = float(operators.volume * np.mean(stretching_density))
    strain_maximum = float(np.max(np.sqrt(np.sum(strain**2, axis=(0, 1)))))
    kinetic_energy = 0.5 * operators.energy_inner_product(projected, projected)
    enstrophy = 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)
    helicity = operators.energy_inner_product(projected, vorticity_hat)
    spectral_density = np.sum(np.abs(vorticity_hat) ** 2, axis=0)
    palinstrophy = float(
        operators.volume * np.sum(operators.wave_number_squared * spectral_density)
    )
    kinetic_fourier = operators.energy_inner_product(projected, rhs_hat)
    kinetic_direct = -2.0 * VISCOSITY * enstrophy
    enstrophy_fourier = operators.energy_inner_product(vorticity_hat, vorticity_rhs_hat)
    enstrophy_direct = signed_stretching - VISCOSITY * palinstrophy
    strain_denominator = 2.0 * enstrophy * strain_maximum
    chi_magnitude = absolute_stretching / strain_denominator if strain_denominator > 0.0 else None
    chi_cancellation = (
        signed_stretching / absolute_stretching if absolute_stretching > 0.0 else None
    )
    chi_stretch = signed_stretching / strain_denominator if strain_denominator > 0.0 else None
    product_error = (
        _relative_error(chi_stretch, chi_magnitude * chi_cancellation)
        if chi_stretch is not None and chi_magnitude is not None and chi_cancellation is not None
        else None
    )
    kinetic_error = abs(kinetic_fourier - kinetic_direct) / max(
        abs(kinetic_fourier),
        abs(kinetic_direct),
        1.0e-14 * kinetic_energy / T_POST,
    )
    enstrophy_error = abs(enstrophy_fourier - enstrophy_direct) / max(
        abs(enstrophy_fourier),
        abs(signed_stretching),
        VISCOSITY * palinstrophy,
        1.0e-14 * enstrophy / T_POST,
    )
    projection_error = float(np.linalg.norm(projected - state)) / max(
        float(np.linalg.norm(state)), DENOMINATOR_FLOOR
    )
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(state)
    divergence_error = float(divergence_numerator) / max(
        float(divergence_denominator), DENOMINATOR_FLOOR
    )
    zero_mean = float(np.max(np.abs(state[:, 0, 0, 0])))
    outside_mask = float(np.max(np.abs(state[:, ~operators.dealias_mask]), initial=0.0))
    lu_denominator = (
        LU_DOERING_NUMERATOR / (LU_DOERING_DENOMINATOR_FACTOR * pi**4 * VISCOSITY**3) * enstrophy**3
    )
    lu_ratio = enstrophy_fourier / lu_denominator if lu_denominator > 0.0 else None
    tail = compute_modal_tail_summary(operators, state)
    retained = None
    retained_hash = None
    if step_index % request.configuration.common_state_stride == 0:
        compact = compact_strict_state(operators, state)
        retained = G2RetainedState(
            step_index=step_index,
            sha256=compact.sha256,
            compact_state=compact.compact_state,
        )
        retained_hash = retained.sha256
    absolute_error = _relative_error(absolute_stretching, positive_stretching + negative_stretching)
    signed_error = _relative_error(signed_stretching, positive_stretching - negative_stretching)
    structure_passed = (
        zero_mean == 0.0
        and outside_mask == 0.0
        and projection_error <= 1.0e-12
        and _hermitian_relative_error(state) <= 1.0e-12
        and divergence_error <= 1.0e-12
    )
    identities_passed = kinetic_error <= 1.0e-10 and enstrophy_error <= 1.0e-10
    chi_passed = max(absolute_error, signed_error) <= 1.0e-12 and (
        product_error is None or product_error <= 1.0e-12
    )
    cfl_passed = maximum_stage_cfl <= 0.4
    lu_passed = lu_ratio is not None and lu_ratio <= 1.0
    resolution_passed = (
        structure_passed
        and identities_passed
        and chi_passed
        and cfl_passed
        and lu_passed
        and tail.passed
    )
    sample = G2PostHorizonDiagnosticSample(
        configuration_id=request.configuration.configuration_id,
        role=request.role,
        step_index=step_index,
        physical_time=step_index * request.configuration.time_step,
        retained_state_sha256=retained_hash,
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        helicity=helicity,
        palinstrophy=palinstrophy,
        signed_stretching=signed_stretching,
        positive_stretching=positive_stretching,
        negative_stretching=negative_stretching,
        absolute_stretching=absolute_stretching,
        strain_frobenius_maximum=strain_maximum,
        chi_magnitude=chi_magnitude,
        chi_cancellation=chi_cancellation,
        chi_stretch=chi_stretch,
        kinetic_derivative_fourier=kinetic_fourier,
        kinetic_derivative_direct=kinetic_direct,
        enstrophy_derivative_fourier=enstrophy_fourier,
        enstrophy_derivative_direct=enstrophy_direct,
        kinetic_derivative_relative_error=kinetic_error,
        enstrophy_derivative_relative_error=enstrophy_error,
        stretching_reconstruction_relative_error=max(absolute_error, signed_error),
        chi_product_relative_error=product_error,
        projection_relative_error=projection_error,
        hermitian_relative_error=_hermitian_relative_error(state),
        divergence_relative_error=divergence_error,
        zero_mean_maximum=zero_mean,
        outside_dealias_mask_maximum=outside_mask,
        rk_stage_cfl_values=rk_stage_cfl_values,
        terminal_cfl=terminal_cfl,
        maximum_stage_cfl=maximum_stage_cfl,
        lu_doering_ratio=lu_ratio,
        tail=tail,
        structure_passed=structure_passed,
        pointwise_identities_passed=identities_passed,
        chi_reconstruction_passed=chi_passed,
        cfl_passed=cfl_passed,
        lu_doering_passed=lu_passed,
        resolution_passed=resolution_passed,
    )
    return sample, retained


def build_balance_prefixes(
    configuration: G2NumericalConfiguration,
    samples: Sequence[G2PostHorizonDiagnosticSample],
) -> tuple[G2BalancePrefix, ...]:
    if len(samples) < 3:
        return ()
    integrated_enstrophy = composite_simpson_prefixes(
        tuple(sample.enstrophy for sample in samples), configuration.time_step
    )
    integrated_stretching = composite_simpson_prefixes(
        tuple(sample.signed_stretching for sample in samples), configuration.time_step
    )
    integrated_palinstrophy = composite_simpson_prefixes(
        tuple(sample.palinstrophy for sample in samples), configuration.time_step
    )
    prefixes: list[G2BalancePrefix] = []
    for integral_index, step_index in enumerate(range(2, len(samples), 2)):
        terminal = samples[step_index]
        enstrophy_integral = integrated_enstrophy[integral_index]
        stretching_integral = integrated_stretching[integral_index]
        palinstrophy_integral = integrated_palinstrophy[integral_index]
        kinetic_change = terminal.kinetic_energy - samples[0].kinetic_energy
        kinetic_dissipation = 2.0 * VISCOSITY * enstrophy_integral
        kinetic_residual = abs(kinetic_change + kinetic_dissipation) / max(
            abs(kinetic_change),
            abs(kinetic_dissipation),
            1.0e-14 * samples[0].kinetic_energy,
        )
        enstrophy_change = terminal.enstrophy - samples[0].enstrophy
        viscous = VISCOSITY * palinstrophy_integral
        enstrophy_residual = abs(enstrophy_change - stretching_integral + viscous) / max(
            abs(enstrophy_change),
            abs(stretching_integral),
            abs(viscous),
            1.0e-14 * samples[0].enstrophy,
        )
        prefixes.append(
            G2BalancePrefix(
                configuration_id=configuration.configuration_id,
                step_index=step_index,
                physical_time=terminal.physical_time,
                initial_kinetic_energy=samples[0].kinetic_energy,
                initial_enstrophy=samples[0].enstrophy,
                kinetic_energy_change=kinetic_change,
                integrated_kinetic_dissipation=kinetic_dissipation,
                enstrophy_change=enstrophy_change,
                integrated_enstrophy=enstrophy_integral,
                integrated_stretching=stretching_integral,
                integrated_palinstrophy=palinstrophy_integral,
                kinetic_relative_residual=kinetic_residual,
                enstrophy_relative_residual=enstrophy_residual,
                passed=kinetic_residual <= 1.0e-3 and enstrophy_residual <= 1.0e-3,
            )
        )
    return tuple(prefixes)


_NEW_HIERARCHY_STEP_COUNT: StepIndex = 0
_MAXIMUM_AGGREGATE_RSS_OBSERVED: StepIndex = 0
_WORKER_STARTED: GatePassedFlag = False
_LAST_RESOURCE_PREFLIGHT: G2ResourcePreflight | None = None


def new_hierarchy_step_count() -> StepIndex:
    return _NEW_HIERARCHY_STEP_COUNT


def _maximum_resident_set_bytes() -> StepIndex:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def enforce_worker_address_space_limit() -> Literal[True]:
    if not hasattr(resource, "RLIMIT_AS"):
        raise RuntimeError("worker address-space guard is unsupported")
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    requested = WORKER_ADDRESS_SPACE_MAXIMUM_BYTES
    if hard != resource.RLIM_INFINITY:
        requested = min(requested, hard)
    if soft == resource.RLIM_INFINITY or soft > requested:
        resource.setrlimit(resource.RLIMIT_AS, (requested, hard))
    effective, _effective_hard = resource.getrlimit(resource.RLIMIT_AS)
    if effective == resource.RLIM_INFINITY or effective > WORKER_ADDRESS_SPACE_MAXIMUM_BYTES:
        raise RuntimeError("worker address-space guard was not enforced")
    return True


def execute_post_horizon_trajectory(
    request: G2TrajectoryExecutionRequest,
    artifact_boundary: G2ArtifactBoundary,
    integrator_factory: G2IntegratorFactory = FixedStepIntegratingFactorRK4,
) -> G2TrajectoryExecution:
    global _MAXIMUM_AGGREGATE_RSS_OBSERVED, _NEW_HIERARCHY_STEP_COUNT, _WORKER_STARTED
    sink = artifact_boundary.open_run(request)
    started_monotonic = monotonic()
    integrator = integrator_factory(request.configuration.integration_config())
    _WORKER_STARTED = True
    operators = integrator.operators
    state = request.initial_state.as_array()
    samples: list[G2PostHorizonDiagnosticSample] = []
    initial_sample, retained = compute_post_horizon_diagnostic(
        request, operators, state, 0, None, None
    )
    samples.append(initial_sample)
    sink.write_sample(initial_sample)
    if retained is not None:
        sink.write_state(retained)
    failure: G2FailureMetadata | None = None
    for step_index in range(1, request.configuration.step_count + 1):
        if monotonic() - started_monotonic > WORKER_WALL_MAXIMUM_SECONDS:
            raise RuntimeError("post-horizon worker wall ceiling exceeded")
        worker_rss = _maximum_resident_set_bytes()
        _MAXIMUM_AGGREGATE_RSS_OBSERVED = max(_MAXIMUM_AGGREGATE_RSS_OBSERVED, worker_rss)
        if worker_rss > WORKER_ADDRESS_SPACE_MAXIMUM_BYTES:
            raise RuntimeError("post-horizon worker RSS ceiling exceeded")
        aggregate_rss = _process_tree_rss_bytes(os.getpid())
        _MAXIMUM_AGGREGATE_RSS_OBSERVED = max(_MAXIMUM_AGGREGATE_RSS_OBSERVED, aggregate_rss)
        if aggregate_rss > AGGREGATE_RSS_MAXIMUM_BYTES:
            raise RuntimeError("post-horizon aggregate RSS ceiling exceeded")
        _NEW_HIERARCHY_STEP_COUNT += 1
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                terminal, stages = integrator.step_with_stages(state)
        except FloatingPointError:
            failure = G2FailureMetadata(
                phase="rk_stage",
                failure_kind="nonfinite",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=None,
                terminal_cfl=None,
                offending_value=None,
                ceiling=None,
            )
            break
        if not all(_field_is_finite(candidate) for candidate in stages):
            failure = G2FailureMetadata(
                phase="rk_stage",
                failure_kind="nonfinite",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=None,
                terminal_cfl=None,
                offending_value=None,
                ceiling=None,
            )
            break
        stage_cfl_sequence = tuple(
            advective_cfl(operators, candidate, request.configuration.time_step)
            for candidate in stages
        )
        if len(stage_cfl_sequence) != 4:
            raise RuntimeError("integrator did not return four RK stages")
        stage_cfl_values: G2RkStageCflValues = (
            stage_cfl_sequence[0],
            stage_cfl_sequence[1],
            stage_cfl_sequence[2],
            stage_cfl_sequence[3],
        )
        if not _field_is_finite(terminal):
            failure = G2FailureMetadata(
                phase="terminal",
                failure_kind="nonfinite",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=stage_cfl_values,
                terminal_cfl=None,
                offending_value=None,
                ceiling=None,
            )
            break
        terminal_cfl = advective_cfl(operators, terminal, request.configuration.time_step)
        if not all(_state_structure_passed(operators, candidate) for candidate in stages):
            failure = G2FailureMetadata(
                phase="rk_stage",
                failure_kind="structural",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=stage_cfl_values,
                terminal_cfl=terminal_cfl,
                offending_value=None,
                ceiling=None,
            )
            break
        maximum_cfl = max(*stage_cfl_values, terminal_cfl)
        if maximum_cfl > 0.4:
            failure = G2FailureMetadata(
                phase="rk_stage",
                failure_kind="stage_cfl",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=stage_cfl_values,
                terminal_cfl=terminal_cfl,
                offending_value=maximum_cfl,
                ceiling=0.4,
            )
            break
        state = terminal
        del stages, terminal
        try:
            sample, retained = compute_post_horizon_diagnostic(
                request,
                operators,
                state,
                step_index,
                stage_cfl_values,
                terminal_cfl,
            )
        except FloatingPointError:
            failure = G2FailureMetadata(
                phase="endpoint_diagnostic",
                failure_kind="nonfinite",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=stage_cfl_values,
                terminal_cfl=terminal_cfl,
                offending_value=None,
                ceiling=None,
            )
            break
        if not sample.structure_passed:
            failure = G2FailureMetadata(
                phase="endpoint_diagnostic",
                failure_kind="structural",
                last_valid_index=samples[-1].step_index,
                attempted_index=step_index,
                rk_stage_cfl_values=stage_cfl_values,
                terminal_cfl=terminal_cfl,
                offending_value=None,
                ceiling=None,
            )
            break
        samples.append(sample)
        sink.write_sample(sample)
        if retained is not None:
            sink.write_state(retained)
    balance_prefixes = build_balance_prefixes(request.configuration, samples)
    resources = G2RunResourceMeasurements(
        process_id=os.getpid(),
        started_monotonic=started_monotonic,
        ended_monotonic=monotonic(),
        maximum_rss_bytes=_maximum_resident_set_bytes(),
    )
    if failure is None:
        envelope: G2RunEnvelope = G2CompletedRun(
            kind="completed",
            run_id=request.run_id,
            configuration_id=request.configuration.configuration_id,
            role=request.role,
            sample_count=len(samples),
            state_count=sum(sample.retained_state_sha256 is not None for sample in samples),
            balance_prefix_count=len(balance_prefixes),
            terminal_index=request.configuration.step_count,
            terminal_time=T_POST,
            resources=resources,
            resolution_passed=all(sample.resolution_passed for sample in samples)
            and all(prefix.passed for prefix in balance_prefixes),
        )
    else:
        envelope = G2FailedPrefixRun(
            kind="failed_prefix",
            run_id=request.run_id,
            configuration_id=request.configuration.configuration_id,
            role=request.role,
            last_valid_index=failure.last_valid_index,
            attempted_index=failure.attempted_index,
            failure=failure,
            resources=resources,
        )
    execution = G2TrajectoryExecution(
        envelope=envelope,
        samples=tuple(samples),
        balance_prefixes=balance_prefixes,
    )
    sink.seal(execution)
    return execution


def execute_hierarchy_with(
    requests: tuple[G2TrajectoryExecutionRequest, ...],
    executor: G2TrajectoryExecutor,
) -> tuple[G2RunEnvelope, ...]:
    protocol = frozen_g2_post_horizon_protocol()
    expected = tuple(
        (configuration.configuration_id, role)
        for configuration in protocol.configurations
        for role in protocol.roles
    )
    actual = tuple((request.configuration.configuration_id, request.role) for request in requests)
    if actual != expected:
        raise ValueError("post-horizon hierarchy requests are missing or reordered")
    return tuple(executor(request) for request in requests)


def replay_hierarchy_with(
    expected: tuple[G2RunEnvelope, ...],
    requests: tuple[G2TrajectoryExecutionRequest, ...],
    executor: G2TrajectoryExecutor,
) -> GatePassedFlag:
    replayed = execute_hierarchy_with(requests, executor)
    return tuple(item.model_dump_json() for item in replayed) == tuple(
        item.model_dump_json() for item in expected
    )


def independently_recompute_references_with(
    requests: tuple[G2TrajectoryExecutionRequest, ...],
    executor: G2TrajectoryExecutor,
) -> tuple[G2RunEnvelope, G2RunEnvelope]:
    references = tuple(
        request for request in requests if request.configuration.configuration_id == "n96-h2"
    )
    if len(references) != 2:
        raise ValueError("independent reference set must contain both N96/h2 roles")
    first, second = (executor(request) for request in references)
    return first, second


def require_frozen_post_horizon_environment() -> GatePassedFlag:
    if NUMPY_IMPORTED_BEFORE_PACKAGE:
        raise RuntimeError("NumPy was imported before the numerical bootstrap")
    expected = tuple("1" for _name in NUMERICAL_THREAD_ENVIRONMENT)
    if NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != expected:
        raise RuntimeError("numerical thread variables were not frozen before NumPy import")
    actual = tuple(os.environ.get(name) for name in NUMERICAL_THREAD_ENVIRONMENT)
    if actual != expected:
        raise RuntimeError("numerical thread variables changed after bootstrap")
    return True


def require_authoritative_states() -> G2AuthoritativeStates:
    step_count_before = new_hierarchy_step_count()
    require_frozen_post_horizon_environment()
    old_result = sealed_diagnostic.run_g2_trajectory_depletion_diagnostics()
    old_digest = sha256(old_result.model_dump_json().encode("utf-8")).hexdigest()
    if old_digest != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256:
        raise RuntimeError("sealed trajectory diagnostic identity changed")
    fixed_execution = reconnaissance._run_g2_fixed_field_reevaluation_execution()
    source_digest = reconnaissance._require_fixed_field_source_preflight(
        fixed_execution.source_reconnaissance_execution
    )
    reconnaissance._require_fixed_field_transfer_preflight(fixed_execution.transfers)
    fixed_digest = sha256(fixed_execution.result.model_dump_json().encode("utf-8")).hexdigest()
    if source_digest != sealed_diagnostic.SOURCE_RECONNAISSANCE_RESULT_SHA256:
        raise RuntimeError("sealed reconnaissance identity changed")
    if fixed_digest != sealed_diagnostic.SOURCE_FIXED_FIELD_RESULT_SHA256:
        raise RuntimeError("sealed fixed-field identity changed")
    _initial_preflight, initial_n48 = sealed_diagnostic._raw_transferred_field_preflight(
        "initial_optimizer_field",
        fixed_execution.transfers[0].transferred_field,
    )
    _fifth_preflight, fifth_n48 = sealed_diagnostic._raw_transferred_field_preflight(
        "accepted_iteration_5_field",
        fixed_execution.transfers[1].transferred_field,
    )
    initial_n96_raw = transfer_projected_n48_to_n96(initial_n48)
    fifth_n96_raw = transfer_projected_n48_to_n96(fifth_n48)
    configuration = configuration_by_id("n96-h0")
    operators = SpectralOperators(configuration.integration_config())
    initial_n96 = freeze_optimizer_fourier_field(operators.project(initial_n96_raw.as_array()))
    fifth_n96 = freeze_optimizer_fourier_field(operators.project(fifth_n96_raw.as_array()))
    _require_initial_state_preflight(operators, initial_n96)
    _require_initial_state_preflight(operators, fifth_n96)
    if new_hierarchy_step_count() != step_count_before:
        raise RuntimeError("source preflight executed a new hierarchy step")
    return G2AuthoritativeStates(
        initial_n48=initial_n48,
        fifth_n48=fifth_n48,
        initial_n96=initial_n96,
        fifth_n96=fifth_n96,
    )


def _require_initial_state_preflight(
    operators: SpectralOperators,
    state: G2OptimizerFourierField,
) -> None:
    array = state.as_array()
    projected = operators.project(array)
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(array)
    enstrophy = optimizer_enstrophy(operators, array)
    conditions = (
        array.shape == operators.velocity_shape,
        array.dtype.str == "<c16",
        bool(array.flags.c_contiguous),
        _field_is_finite(array),
        np.count_nonzero(array[:, 0, 0, 0]) == 0,
        np.count_nonzero(array[:, ~operators.dealias_mask]) == 0,
        _hermitian_relative_error(array) <= 1.0e-12,
        float(divergence_numerator) / max(float(divergence_denominator), DENOMINATOR_FLOOR)
        <= 1.0e-12,
        abs(enstrophy - 37.0) / max(enstrophy, 37.0) <= reconnaissance.TRANSFER_ENSTROPHY_TOLERANCE,
        float(np.linalg.norm(projected - array))
        / max(float(np.linalg.norm(array)), DENOMINATOR_FLOOR)
        <= 1.0e-12,
    )
    if not all(conditions):
        raise RuntimeError("post-horizon initial-state preflight failed")


def build_hierarchy_requests(
    states: G2AuthoritativeStates,
) -> tuple[G2TrajectoryExecutionRequest, ...]:
    protocol = frozen_g2_post_horizon_protocol()
    state_by_grid_and_role = {
        (48, "initial_optimizer_field"): states.initial_n48,
        (48, "accepted_iteration_5_field"): states.fifth_n48,
        (96, "initial_optimizer_field"): states.initial_n96,
        (96, "accepted_iteration_5_field"): states.fifth_n96,
    }
    return tuple(
        G2TrajectoryExecutionRequest(
            run_id=f"g2-post-{configuration.configuration_id}-{role}",
            configuration=configuration,
            role=role,
            initial_state=state_by_grid_and_role[(configuration.grid_size, role)],
        )
        for configuration in protocol.configurations
        for role in protocol.roles
    )


def run_post_horizon_with(
    states: G2AuthoritativeStates,
    executor: G2TrajectoryExecutor,
    replay_verifier: G2ReplayVerifier,
    independent_verifier: G2IndependentVerifier,
) -> tuple[tuple[G2RunEnvelope, ...], GatePassedFlag, GatePassedFlag]:
    requests = build_hierarchy_requests(states)
    envelopes = execute_hierarchy_with(requests, executor)
    replay_passed = replay_verifier(envelopes)
    reference_ids = (
        "g2-post-n96-h2-initial_optimizer_field",
        "g2-post-n96-h2-accepted_iteration_5_field",
    )
    independent_passed = independent_verifier(reference_ids)
    return envelopes, replay_passed, independent_passed


def _available_memory_bytes() -> StepIndex:
    for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
        if line.startswith("MemAvailable:"):
            fields = line.split()
            if len(fields) != 3 or fields[2] != "kB":
                break
            return int(fields[1]) * 1024
    raise RuntimeError("could not read MemAvailable from /proc/meminfo")


def _process_tree_ids(process_id: StepIndex) -> tuple[StepIndex, ...]:
    pending = [process_id]
    observed: list[StepIndex] = []
    while pending:
        current = pending.pop()
        if current in observed:
            continue
        observed.append(current)
        children_path = Path(f"/proc/{current}/task/{current}/children")
        try:
            children = tuple(int(value) for value in children_path.read_text().split())
        except FileNotFoundError:
            children = ()
        pending.extend(children)
    return tuple(observed)


def _process_tree_rss_bytes(process_id: StepIndex) -> StepIndex:
    total = 0
    for member in _process_tree_ids(process_id):
        status_path = Path(f"/proc/{member}/status")
        try:
            lines = status_path.read_text(encoding="ascii").splitlines()
        except FileNotFoundError:
            continue
        rss_line = next((line for line in lines if line.startswith("VmRSS:")), None)
        if rss_line is None:
            raise RuntimeError("process status omitted VmRSS")
        fields = rss_line.split()
        if len(fields) != 3 or fields[2] != "kB":
            raise RuntimeError("process VmRSS has an unexpected encoding")
        total += int(fields[1]) * 1024
    return total


def observe_resource_preflight(
    destination_parent: EvidenceDirectory,
    requested_workers: StepIndex,
) -> G2ResourcePreflight:
    statistics = os.statvfs(destination_parent)
    available_disk = statistics.f_bavail * statistics.f_frsize
    return resource_preflight_from_measurements(
        available_disk,
        _available_memory_bytes(),
        _process_tree_rss_bytes(os.getpid()),
        requested_workers,
        1,
    )


def _new_campaign_staging_directory(
    output_directory: EvidenceDirectory,
) -> EvidenceDirectory:
    parent = output_directory.parent.resolve(strict=True)
    if parent != output_directory.parent or parent.is_symlink():
        raise ValueError("campaign output parent must be an absolute real directory")
    staging = parent / f"{output_directory.name}.partial"
    if (
        output_directory.exists()
        or output_directory.is_symlink()
        or staging.exists()
        or staging.is_symlink()
    ):
        raise FileExistsError("campaign output or partial path already exists")
    staging.mkdir(mode=0o700)
    return staging


def _attempt_marker(
    mode: G2CommandMode,
    states: G2AuthoritativeStates,
    preflight: G2ResourcePreflight,
    source_authorization: G2SourceAuthorization,
    command: tuple[NonblankText, ...],
) -> G2AttemptMarker:
    return G2AttemptMarker(
        schema_version="g2-post-horizon-attempt-v1",
        mode=mode,
        plan_sha256=PLAN_SHA256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=SOURCE_RECONNAISSANCE_RESULT_SHA256,
        source_fixed_field_result_sha256=SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256,
        initial_integrated_state_sha256=INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=FIFTH_INTEGRATED_STATE_SHA256,
        protocol=frozen_g2_post_horizon_protocol(),
        initial_n48_sha256=authoritative_field_hash(states.initial_n48),
        fifth_n48_sha256=authoritative_field_hash(states.fifth_n48),
        initial_n96_sha256=authoritative_field_hash(states.initial_n96),
        fifth_n96_sha256=authoritative_field_hash(states.fifth_n96),
        numerical_thread_environment=tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT),
        resource_preflight=preflight,
        source_authorization=source_authorization,
        command=command,
    )


def _execute_requests_to_filesystem(
    requests: tuple[G2TrajectoryExecutionRequest, ...],
    boundary: G2FilesystemArtifactBoundary,
    campaign_started_monotonic: DiagnosticValue,
    source_authorization: G2SourceAuthorization,
) -> tuple[G2RunManifest, ...]:
    for request in requests:
        require_source_authorization_unchanged(
            source_authorization,
            allowed_untracked_roots=(boundary.root,),
        )
        if monotonic() - campaign_started_monotonic > CAMPAIGN_WALL_MAXIMUM_SECONDS:
            raise RuntimeError("post-horizon campaign wall ceiling exceeded")
        execute_post_horizon_trajectory(request, boundary)
        require_source_authorization_unchanged(
            source_authorization,
            allowed_untracked_roots=(boundary.root,),
        )
    return tuple(boundary.manifests[request.run_id] for request in requests)


def _manifest_scientific_identity(manifest: G2RunManifest) -> tuple[NonblankText, ...]:
    envelope = manifest.payload.envelope
    envelope_without_resources = envelope.model_dump_json(exclude={"resources"})
    file_identity = tuple(
        f"{item.path}:{item.byte_count}:{item.sha256}" for item in manifest.payload.files
    )
    return (
        manifest.payload.run_id,
        manifest.payload.initial_state_sha256,
        envelope_without_resources,
        *file_identity,
    )


def _read_ledger_samples(run_directory: EvidenceDirectory) -> G2SampleSeries:
    rows = (run_directory / NATIVE_LEDGER_NAME).read_bytes().splitlines()
    return tuple(
        G2PostHorizonDiagnosticSample.model_validate_json(row, strict=True) for row in rows
    )


def load_run_samples(run_directory: EvidenceDirectory) -> G2SampleSeries:
    validate_run_artifact_directory(run_directory)
    return _read_ledger_samples(run_directory)


def load_campaign_samples(checkpoint: EvidenceDirectory) -> G2SampleMap:
    report = load_campaign_report(checkpoint)
    return {
        (manifest.payload.configuration.configuration_id, manifest.payload.role): load_run_samples(
            checkpoint / manifest.payload.run_id
        )
        for manifest in report.run_manifests
    }


def evaluate_peak_events(samples: G2SampleMap) -> tuple[G2EventEvaluation, ...]:
    evaluations: list[G2EventEvaluation] = []
    for configuration in frozen_g2_post_horizon_protocol().configurations:
        series = samples[(configuration.configuration_id, "accepted_iteration_5_field")]
        points = tuple(
            G2PeakSeriesPoint(
                step_index=sample.step_index,
                physical_time=sample.physical_time,
                enstrophy=sample.enstrophy,
                stretching=sample.signed_stretching,
                palinstrophy=sample.palinstrophy,
                enstrophy_derivative=sample.enstrophy_derivative_direct,
            )
            for sample in series
        )
        try:
            event = select_hermite_peak_event(points, configuration.time_step)
        except ValueError as error:
            evaluations.append(
                G2EventEvaluation(
                    configuration_id=configuration.configuration_id,
                    event=None,
                    failure=str(error),
                    passed=False,
                )
            )
        else:
            evaluations.append(
                G2EventEvaluation(
                    configuration_id=configuration.configuration_id,
                    event=event,
                    failure=None,
                    passed=True,
                )
            )
    return tuple(evaluations)


def _sample_at_time(
    samples: G2SampleSeries,
    configuration: G2NumericalConfiguration,
    physical_time: PhysicalTime,
) -> G2PostHorizonDiagnosticSample:
    index = round(physical_time / configuration.time_step)
    if index >= len(samples) or samples[index].physical_time != physical_time:
        raise ValueError("required aggregate time is not an exact native endpoint")
    return samples[index]


def _simpson_integral(
    samples: G2SampleSeries,
    configuration: G2NumericalConfiguration,
    physical_time: PhysicalTime,
    selector: Callable[[G2PostHorizonDiagnosticSample], DiagnosticValue],
    start_time: PhysicalTime = 0.0,
) -> DiagnosticValue:
    start_index = round(start_time / configuration.time_step)
    end_index = round(physical_time / configuration.time_step)
    if (
        start_index < 0
        or end_index >= len(samples)
        or end_index <= start_index
        or (end_index - start_index) % 2
        or samples[start_index].physical_time != start_time
        or samples[end_index].physical_time != physical_time
    ):
        raise ValueError("Simpson interval is not an exact positive even native prefix")
    values = tuple(selector(sample) for sample in samples[start_index : end_index + 1])
    return composite_simpson_prefixes(values, configuration.time_step)[-1]


def _refinement_values(
    values: dict[RunId, DiagnosticValue],
) -> G2RefinementValues:
    expected = tuple(
        configuration.configuration_id
        for configuration in frozen_g2_post_horizon_protocol().configurations
    )
    if tuple(values) != expected:
        raise ValueError("refinement values are missing or reordered")
    return G2RefinementValues(
        n48_h0=values["n48-h0"],
        n48_h1=values["n48-h1"],
        n48_h2=values["n48-h2"],
        n96_h0=values["n96-h0"],
        n96_h1=values["n96-h1"],
        n96_h2=values["n96-h2"],
    )


def _build_decomposition(
    configuration: G2NumericalConfiguration,
    initial: G2SampleSeries,
    fifth: G2SampleSeries,
    physical_time: PhysicalTime,
) -> G2BetweenFieldDecomposition:
    initial_endpoint = _sample_at_time(initial, configuration, physical_time)
    fifth_endpoint = _sample_at_time(fifth, configuration, physical_time)
    enstrophy_difference = fifth_endpoint.enstrophy - initial_endpoint.enstrophy
    initial_difference = fifth[0].enstrophy - initial[0].enstrophy
    stretching = _simpson_integral(
        fifth,
        configuration,
        physical_time,
        lambda sample: sample.signed_stretching,
    ) - _simpson_integral(
        initial,
        configuration,
        physical_time,
        lambda sample: sample.signed_stretching,
    )
    viscous = -VISCOSITY * (
        _simpson_integral(
            fifth,
            configuration,
            physical_time,
            lambda sample: sample.palinstrophy,
        )
        - _simpson_integral(
            initial,
            configuration,
            physical_time,
            lambda sample: sample.palinstrophy,
        )
    )
    residual = abs(enstrophy_difference - initial_difference - stretching - viscous) / max(
        abs(enstrophy_difference),
        abs(initial_difference),
        abs(stretching),
        abs(viscous),
        1.0e-14,
    )
    return G2BetweenFieldDecomposition(
        configuration_id=configuration.configuration_id,
        physical_time=physical_time,
        enstrophy_difference=enstrophy_difference,
        initial_enstrophy_difference=initial_difference,
        integrated_stretching_difference=stretching,
        integrated_viscous_difference=viscous,
        relative_residual=residual,
        passed=residual <= 1.0e-3,
    )


def _required_chi(
    sample: G2PostHorizonDiagnosticSample,
) -> tuple[DiagnosticValue, DiagnosticValue]:
    if sample.chi_cancellation is None or sample.chi_magnitude is None:
        raise ValueError("required chi diagnostic is undefined")
    return sample.chi_cancellation, sample.chi_magnitude


def _build_chi_summary(
    configuration: G2NumericalConfiguration,
    initial: G2SampleSeries,
    fifth: G2SampleSeries,
    anchor: PhysicalTime,
    decay: PhysicalTime,
) -> G2ChiConfigurationSummary:
    named_times = (EVENT_SEARCH_START, anchor, decay)
    cancellation: list[DiagnosticValue] = []
    magnitude: list[DiagnosticValue] = []
    for physical_time in named_times:
        initial_chi = _required_chi(_sample_at_time(initial, configuration, physical_time))
        fifth_chi = _required_chi(_sample_at_time(fifth, configuration, physical_time))
        cancellation.append(fifth_chi[0] - initial_chi[0])
        magnitude.append(initial_chi[1] - fifth_chi[1])
    start_index = round(EVENT_SEARCH_START / configuration.time_step)
    end_index = round(anchor / configuration.time_step)
    cancellation_series: list[DiagnosticValue] = []
    magnitude_series: list[DiagnosticValue] = []
    for index in range(start_index, end_index + 1):
        initial_chi = _required_chi(initial[index])
        fifth_chi = _required_chi(fifth[index])
        cancellation_series.append(fifth_chi[0] - initial_chi[0])
        magnitude_series.append(initial_chi[1] - fifth_chi[1])
    duration = anchor - EVENT_SEARCH_START
    if duration <= 0.0 or (end_index - start_index) % 2:
        raise ValueError("chi-average interval is not a positive even native interval")
    mean_cancellation = (
        composite_simpson_prefixes(tuple(cancellation_series), configuration.time_step)[-1]
        / duration
    )
    mean_magnitude = (
        composite_simpson_prefixes(tuple(magnitude_series), configuration.time_step)[-1] / duration
    )
    return G2ChiConfigurationSummary(
        configuration_id=configuration.configuration_id,
        cancellation_contrast_at_fixed=cancellation[0],
        cancellation_contrast_at_anchor=cancellation[1],
        cancellation_contrast_at_decay=cancellation[2],
        magnitude_contrast_at_fixed=magnitude[0],
        magnitude_contrast_at_anchor=magnitude[1],
        magnitude_contrast_at_decay=magnitude[2],
        mean_cancellation_contrast=mean_cancellation,
        mean_magnitude_contrast=mean_magnitude,
        mean_difference=mean_cancellation - mean_magnitude,
    )


def _first_chi_failure(
    samples: G2SampleMap,
    anchor: PhysicalTime,
    decay: PhysicalTime,
) -> G2ChiFailure | None:
    protocol = frozen_g2_post_horizon_protocol()
    for configuration in protocol.configurations:
        start_index = round(EVENT_SEARCH_START / configuration.time_step)
        anchor_index = round(anchor / configuration.time_step)
        decay_index = round(decay / configuration.time_step)
        used_indices = (*range(start_index, anchor_index + 1), decay_index)
        for role in protocol.roles:
            series = samples[(configuration.configuration_id, role)]
            for step_index in used_indices:
                sample = series[step_index]
                quantities: tuple[tuple[G2ChiQuantity, DiagnosticValue | None], ...] = (
                    ("chi_cancellation", sample.chi_cancellation),
                    ("chi_magnitude", sample.chi_magnitude),
                )
                for quantity, value in quantities:
                    if value is None:
                        return G2ChiFailure(
                            configuration_id=configuration.configuration_id,
                            role=role,
                            step_index=step_index,
                            quantity=quantity,
                        )
    return None


def _compact_state_array(payload: BinaryContent, maximum_mode: StepIndex) -> FourierVelocityField:
    mode_count = 2 * maximum_mode + 1
    expected_bytes = 3 * mode_count**3 * STATE_DTYPE.itemsize
    if len(payload) != expected_bytes:
        raise ValueError("compact state byte size changed")
    return np.frombuffer(payload, dtype=STATE_DTYPE).reshape(
        (3, mode_count, mode_count, mode_count), order="C"
    )


def _tail_from_compact_state(
    payload: BinaryContent,
    grid_size: GridSize,
) -> G2ModalTailSummary:
    maximum_mode = (grid_size - 1) // 3
    field = _compact_state_array(payload, maximum_mode)
    modes = np.arange(-maximum_mode, maximum_mode + 1, dtype=np.float64)
    kx, ky, kz = np.meshgrid(modes, modes, modes, indexing="ij")
    mode_numbers = np.stack((kx, ky, kz))
    wave_numbers = 2.0 * pi * mode_numbers
    vorticity = np.stack(
        (
            1j * (wave_numbers[1] * field[2] - wave_numbers[2] * field[1]),
            1j * (wave_numbers[2] * field[0] - wave_numbers[0] * field[2]),
            1j * (wave_numbers[0] * field[1] - wave_numbers[1] * field[0]),
        )
    )
    vorticity_density = np.sum(np.abs(vorticity) ** 2, axis=0)
    squared_wave_number = np.sum(wave_numbers**2, axis=0)
    return modal_tail_summary_from_density(
        grid_size,
        mode_numbers,
        np.asarray(0.5 * vorticity_density, dtype=np.float64),
        np.asarray(squared_wave_number * vorticity_density, dtype=np.float64),
    )


def shared_compact_state_comparison(
    n48_payload: BinaryContent,
    n96_h1_payload: BinaryContent,
    n96_h2_payload: BinaryContent,
) -> G2SharedStateComparison:
    n48 = _compact_state_array(n48_payload, 15)
    n96_h1 = _compact_state_array(n96_h1_payload, 31)
    n96_h2 = _compact_state_array(n96_h2_payload, 31)
    modes_48 = np.arange(-15, 16, dtype=np.float64)
    modes_96 = np.arange(-31, 32, dtype=np.float64)

    def compact_curl(field: FourierVelocityField, modes: np.ndarray) -> FourierVelocityField:
        kx, ky, kz = np.meshgrid(modes, modes, modes, indexing="ij")
        factor = 2j * pi
        return np.stack(
            (
                factor * (ky * field[2] - kz * field[1]),
                factor * (kz * field[0] - kx * field[2]),
                factor * (kx * field[1] - ky * field[0]),
            )
        )

    omega_48 = compact_curl(n48, modes_48)
    omega_96_h1 = compact_curl(n96_h1, modes_96)
    omega_96_h2 = compact_curl(n96_h2, modes_96)
    shared_96 = omega_96_h2[:, 16:47, 16:47, 16:47]
    spatial_core = float(
        sqrt(
            np.sum(np.abs(shared_96 - omega_48) ** 2)
            / max(float(np.sum(np.abs(shared_96) ** 2)), DENOMINATOR_FLOOR)
        )
    )
    temporal_core = float(
        sqrt(
            np.sum(np.abs(omega_96_h2 - omega_96_h1) ** 2)
            / max(float(np.sum(np.abs(omega_96_h2) ** 2)), DENOMINATOR_FLOOR)
        )
    )
    enstrophy_48 = float(0.5 * np.sum(np.abs(omega_48) ** 2))
    enstrophy_96_h1 = float(0.5 * np.sum(np.abs(omega_96_h1) ** 2))
    enstrophy_96_h2 = float(0.5 * np.sum(np.abs(omega_96_h2) ** 2))
    spatial_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_48)
    temporal_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_96_h1)
    passed = all(
        value <= SHARED_STATE_CEILING
        for value in (spatial_core, temporal_core, spatial_enstrophy, temporal_enstrophy)
    )
    return G2SharedStateComparison(
        spatial_core_relative_error=spatial_core,
        temporal_core_relative_error=temporal_core,
        spatial_enstrophy_relative_error=spatial_enstrophy,
        temporal_enstrophy_relative_error=temporal_enstrophy,
        passed=passed,
    )


def _read_compact_state(
    run_directory: EvidenceDirectory,
    common_index: StepIndex,
    byte_count: StepIndex,
) -> BinaryContent:
    with (run_directory / STATE_FILE_NAME).open("rb") as handle:
        handle.seek(common_index * byte_count)
        payload = handle.read(byte_count)
    if len(payload) != byte_count:
        raise RuntimeError("retained common state is missing")
    return payload


def build_shared_state_rows(checkpoint: EvidenceDirectory) -> tuple[G2SharedStateAtTime, ...]:
    rows: list[G2SharedStateAtTime] = []
    for role in frozen_g2_post_horizon_protocol().roles:
        run_prefix = "g2-post-"
        n48 = checkpoint / f"{run_prefix}n48-h2-{role}"
        n96_h1 = checkpoint / f"{run_prefix}n96-h1-{role}"
        n96_h2 = checkpoint / f"{run_prefix}n96-h2-{role}"
        n48_bytes = artifact_layout("n48-h2").bytes_per_state
        n96_h1_bytes = artifact_layout("n96-h1").bytes_per_state
        n96_h2_bytes = artifact_layout("n96-h2").bytes_per_state
        for common_index in range(COMMON_STATE_COUNT):
            comparison = shared_compact_state_comparison(
                _read_compact_state(n48, common_index, n48_bytes),
                _read_compact_state(n96_h1, common_index, n96_h1_bytes),
                _read_compact_state(n96_h2, common_index, n96_h2_bytes),
            )
            rows.append(
                G2SharedStateAtTime(
                    role=role,
                    common_index=common_index,
                    physical_time=common_index * COMMON_ANALYSIS_STEP,
                    comparison=comparison,
                )
            )
    return tuple(rows)


def build_scientific_aggregate(
    checkpoint: EvidenceDirectory,
    samples: G2SampleMap,
    evaluations: tuple[G2EventEvaluation, ...],
) -> G2ScientificAggregate:
    configurations = frozen_g2_post_horizon_protocol().configurations
    expected_ids = tuple(configuration.configuration_id for configuration in configurations)
    if tuple(item.configuration_id for item in evaluations) != expected_ids or not all(
        item.passed and item.event is not None for item in evaluations
    ):
        raise ValueError("scientific aggregate requires six qualified events")
    events = {item.configuration_id: item.event for item in evaluations if item.event is not None}
    reference_event = events["n96-h2"]
    anchor = analysis_anchor(reference_event.peak_time)
    decay = anchor + DECAY_INTERVAL
    if decay > T_POST:
        raise ValueError("reference event leaves no frozen decay endpoint")

    observable_values: dict[
        RunId,
        tuple[G2ObservableKind, dict[RunId, DiagnosticValue]],
    ] = {}

    def add_observable(
        name: RunId,
        kind: G2ObservableKind,
        configuration_id: RunId,
        value: DiagnosticValue,
    ) -> None:
        existing = observable_values.setdefault(name, (kind, {}))
        if existing[0] != kind or configuration_id in existing[1]:
            raise ValueError("aggregate observable is duplicated or changes kind")
        existing[1][configuration_id] = value

    decompositions: list[G2BetweenFieldDecomposition] = []
    chi_summaries: list[G2ChiConfigurationSummary] = []
    chi_failure = _first_chi_failure(samples, anchor, decay)
    decay_by_configuration: dict[RunId, DiagnosticValue] = {}
    amplification_by_configuration: dict[RunId, DiagnosticValue] = {}
    for configuration in configurations:
        configuration_id = configuration.configuration_id
        initial = samples[(configuration_id, "initial_optimizer_field")]
        fifth = samples[(configuration_id, "accepted_iteration_5_field")]
        event = events[configuration_id]
        decay_sample = _sample_at_time(fifth, configuration, decay)
        anchor_initial = _sample_at_time(initial, configuration, anchor)
        anchor_fifth = _sample_at_time(fifth, configuration, anchor)
        terminal_initial = _sample_at_time(initial, configuration, T_POST)
        terminal_fifth = _sample_at_time(fifth, configuration, T_POST)
        amplification = event.peak_enstrophy / fifth[0].enstrophy
        decay_value = event.peak_enstrophy - decay_sample.enstrophy
        amplification_by_configuration[configuration_id] = amplification
        decay_by_configuration[configuration_id] = decay_value
        primary_values: tuple[tuple[RunId, G2ObservableKind, DiagnosticValue], ...] = (
            ("peak-time", "peak_time", event.peak_time),
            ("peak-enstrophy", "smooth", event.peak_enstrophy),
            ("peak-amplification", "smooth", amplification),
            ("postpeak-decay", "smooth", decay_value),
            (
                "anchor-enstrophy-advantage",
                "smooth",
                anchor_fifth.enstrophy - anchor_initial.enstrophy,
            ),
            (
                "terminal-enstrophy-advantage",
                "smooth",
                terminal_fifth.enstrophy - terminal_initial.enstrophy,
            ),
        )
        for name, kind, value in primary_values:
            add_observable(name, kind, configuration_id, value)
        for role, series in (
            ("initial", initial),
            ("fifth", fifth),
        ):
            for label, physical_time in (("fixed", EVENT_SEARCH_START), ("terminal", T_POST)):
                sample = _sample_at_time(series, configuration, physical_time)
                for primitive, value in (
                    ("kinetic-energy", sample.kinetic_energy),
                    ("enstrophy", sample.enstrophy),
                    ("helicity", sample.helicity),
                    ("palinstrophy", sample.palinstrophy),
                    ("stretching", sample.signed_stretching),
                ):
                    add_observable(
                        f"{role}-{primitive}-{label}",
                        "smooth",
                        configuration_id,
                        value,
                    )
        for label, physical_time in (
            ("fixed", EVENT_SEARCH_START),
            ("anchor", anchor),
            ("decay", decay),
            ("terminal", T_POST),
        ):
            decomposition = _build_decomposition(configuration, initial, fifth, physical_time)
            decompositions.append(decomposition)
            add_observable(
                f"decomposition-stretching-{label}",
                "smooth",
                configuration_id,
                decomposition.integrated_stretching_difference,
            )
            add_observable(
                f"decomposition-viscous-{label}",
                "smooth",
                configuration_id,
                decomposition.integrated_viscous_difference,
            )
            add_observable(
                f"decomposition-enstrophy-{label}",
                "smooth",
                configuration_id,
                decomposition.enstrophy_difference,
            )
        if chi_failure is None:
            chi = _build_chi_summary(configuration, initial, fifth, anchor, decay)
            chi_summaries.append(chi)
            for name, value in (
                ("chi-cancel-fixed", chi.cancellation_contrast_at_fixed),
                ("chi-cancel-anchor", chi.cancellation_contrast_at_anchor),
                ("chi-cancel-decay", chi.cancellation_contrast_at_decay),
                ("chi-magnitude-fixed", chi.magnitude_contrast_at_fixed),
                ("chi-magnitude-anchor", chi.magnitude_contrast_at_anchor),
                ("chi-magnitude-decay", chi.magnitude_contrast_at_decay),
                ("chi-cancel-mean", chi.mean_cancellation_contrast),
                ("chi-magnitude-mean", chi.mean_magnitude_contrast),
                ("chi-mean-difference", chi.mean_difference),
            ):
                add_observable(name, "chi", configuration_id, value)
    if chi_failure is not None:
        for name in tuple(observable_values):
            if name.startswith("chi-"):
                del observable_values[name]
    refinement_rows = tuple(
        build_refinement_row(name, kind, _refinement_values(values))
        for name, (kind, values) in observable_values.items()
    )
    row_by_name = {row.observable: row for row in refinement_rows}
    peak_uncertainty = row_by_name["peak-enstrophy"].uncertainty
    peak_interiority: list[G2PeakInteriority] = []
    for configuration in configurations:
        configuration_id = configuration.configuration_id
        series = samples[(configuration_id, "accepted_iteration_5_field")]
        event = events[configuration_id]
        maximum = max(sample.enstrophy for sample in series)
        earliest = next(sample.step_index for sample in series if sample.enstrophy == maximum)
        bracket_contains = (
            event.peak_time > EVENT_SEARCH_START
            and series[event.right_index].physical_time <= EVENT_BRACKET_RIGHT_CEILING
            and earliest in (event.left_index, event.right_index)
        )
        competitors_separated = all(
            event.peak_enstrophy - sample.enstrophy > peak_uncertainty
            for sample in series
            if sample.step_index not in (event.left_index, event.right_index)
        )
        peak_interiority.append(
            G2PeakInteriority(
                configuration_id=configuration_id,
                earliest_global_maximum_index=earliest,
                event_bracket_contains_global_maximum=bracket_contains,
                every_competing_sample_separated=competitors_separated,
                passed=bracket_contains and competitors_separated,
            )
        )
    decay_uncertainty = row_by_name["postpeak-decay"].uncertainty
    decay_passed = all(
        decay_by_configuration[configuration.configuration_id] > decay_uncertainty
        and decay_by_configuration[configuration.configuration_id]
        >= 1.0e-3 * events[configuration.configuration_id].peak_enstrophy
        for configuration in configurations
    )

    def every_value_above(name: RunId, threshold: DiagnosticValue = 0.0) -> GatePassedFlag:
        row = row_by_name[name]
        return all(value - threshold > row.uncertainty for value in row.values.canonical())

    def every_value_below(name: RunId) -> GatePassedFlag:
        row = row_by_name[name]
        return all(value < -row.uncertainty for value in row.values.canonical())

    amplification_passed = every_value_above("peak-amplification", 1.0)
    sign_checks = [
        every_value_above("anchor-enstrophy-advantage"),
        every_value_above("terminal-enstrophy-advantage"),
    ]
    for label in ("fixed", "anchor", "decay", "terminal"):
        sign_checks.extend(
            (
                every_value_above(f"decomposition-stretching-{label}"),
                every_value_below(f"decomposition-viscous-{label}"),
                every_value_above(f"decomposition-enstrophy-{label}"),
            )
        )
    if chi_failure is None:
        sign_checks.extend(
            every_value_above(name)
            for name in (
                "chi-cancel-fixed",
                "chi-cancel-anchor",
                "chi-cancel-decay",
                "chi-magnitude-fixed",
                "chi-magnitude-anchor",
                "chi-magnitude-decay",
                "chi-cancel-mean",
                "chi-magnitude-mean",
                "chi-mean-difference",
            )
        )
    else:
        sign_checks.append(False)
    shared_states = build_shared_state_rows(checkpoint)
    return G2ScientificAggregate(
        reference_anchor=anchor,
        reference_decay_time=decay,
        peak_interiority=tuple(peak_interiority),
        decompositions=tuple(decompositions),
        chi_summaries=tuple(chi_summaries),
        chi_failure=chi_failure,
        refinement_rows=refinement_rows,
        shared_states=shared_states,
        peak_interiority_passed=all(item.passed for item in peak_interiority),
        amplification_passed=amplification_passed,
        decay_passed=decay_passed,
        scientific_signs_passed=all(sign_checks),
    )


def _require_manifest_authority_bindings(
    marker: G2AttemptMarker,
    manifests: tuple[G2RunManifest, ...],
) -> GatePassedFlag:
    authoritative_state_hashes: dict[tuple[StepIndex, G2PostHorizonRole], Sha256Digest] = {
        (48, "initial_optimizer_field"): marker.initial_n48_sha256,
        (48, "accepted_iteration_5_field"): marker.fifth_n48_sha256,
        (96, "initial_optimizer_field"): marker.initial_n96_sha256,
        (96, "accepted_iteration_5_field"): marker.fifth_n96_sha256,
    }
    if any(
        manifest.payload.attempt_marker_sha256 != attempt_marker_digest(marker)
        or manifest.payload.authorized_head_commit != marker.source_authorization.head_commit
        or manifest.payload.resource_preflight != marker.resource_preflight
        or manifest.payload.initial_state_sha256
        != authoritative_state_hashes[
            (manifest.payload.configuration.grid_size, manifest.payload.role)
        ]
        for manifest in manifests
    ):
        raise RuntimeError("campaign manifest authority binding changed")
    return True


def _read_initial_full_state(
    checkpoint: EvidenceDirectory,
    manifest: G2RunManifest,
) -> G2OptimizerFourierField:
    configuration = manifest.payload.configuration
    state_path = checkpoint / manifest.payload.run_id / STATE_FILE_NAME
    with state_path.open("rb") as handle:
        payload = handle.read(manifest.payload.layout.bytes_per_state)
    operators = SpectralOperators(configuration.integration_config())
    state = _inflate_compact_strict_state(payload, configuration, operators)
    return freeze_optimizer_fourier_field(state)


def _require_transferred_initial_state_bindings(
    checkpoint: EvidenceDirectory,
    marker: G2AttemptMarker,
    manifests: tuple[G2RunManifest, ...],
) -> GatePassedFlag:
    manifests_by_key = {
        (manifest.payload.configuration.configuration_id, manifest.payload.role): manifest
        for manifest in manifests
    }
    n96_operators = SpectralOperators(configuration_by_id("n96-h0").integration_config())
    expected_hashes = {
        "initial_optimizer_field": marker.initial_n96_sha256,
        "accepted_iteration_5_field": marker.fifth_n96_sha256,
    }
    for role in frozen_g2_post_horizon_protocol().roles:
        n48_state = _read_initial_full_state(
            checkpoint,
            manifests_by_key[("n48-h0", role)],
        )
        n96_state = _read_initial_full_state(
            checkpoint,
            manifests_by_key[("n96-h0", role)],
        )
        transferred = transfer_projected_n48_to_n96(n48_state)
        expected_n96 = freeze_optimizer_fourier_field(n96_operators.project(transferred.as_array()))
        if (
            expected_n96.to_bytes() != n96_state.to_bytes()
            or authoritative_field_hash(expected_n96) != expected_hashes[role]
        ):
            raise RuntimeError("N96 initial state does not reconstruct from N48 authority")
    return True


def load_campaign_report(checkpoint: EvidenceDirectory) -> G2CampaignReport:
    if checkpoint.is_symlink() or not checkpoint.is_dir():
        raise ValueError("checkpoint must be a real directory")
    report = G2CampaignReport.model_validate_json(
        (checkpoint / CAMPAIGN_REPORT_NAME).read_bytes(), strict=True
    )
    index = load_campaign_artifact_index(checkpoint)
    marker_path = checkpoint / "attempt.json"
    marker = G2AttemptMarker.model_validate_json(marker_path.read_bytes(), strict=True)
    if _sha256_file(marker_path) != report.attempt_marker_sha256:
        raise RuntimeError("campaign attempt marker digest changed")
    loaded = tuple(
        validate_run_artifact_directory(checkpoint / manifest.payload.run_id)
        for manifest in report.run_manifests
    )
    _require_manifest_authority_bindings(marker, loaded)
    if report.mode != "independent":
        _require_transferred_initial_state_bindings(checkpoint, marker, loaded)
    if (
        loaded != report.run_manifests
        or marker.mode != report.mode
        or index.payload.attempt_marker_sha256 != report.attempt_marker_sha256
        or marker.source_authorization != report.source_authorization_after
    ):
        raise RuntimeError("campaign report does not match its durable children")
    expected_entries = {
        "attempt.json",
        ARTIFACT_INDEX_NAME,
        CAMPAIGN_REPORT_NAME,
        *(manifest.payload.run_id for manifest in report.run_manifests),
    }
    if {item.name for item in checkpoint.iterdir()} != expected_entries:
        raise RuntimeError("campaign artifact directory entry set changed")
    if report.mode != "independent":
        completed_resolution = all(
            isinstance(manifest.payload.envelope, G2CompletedRun)
            and manifest.payload.envelope.resolution_passed
            for manifest in loaded
        )
        reconstructed_events: tuple[G2EventEvaluation, ...] = ()
        reconstructed_aggregate: G2ScientificAggregate | None = None
        if completed_resolution:
            samples = {
                (
                    manifest.payload.configuration.configuration_id,
                    manifest.payload.role,
                ): _read_ledger_samples(checkpoint / manifest.payload.run_id)
                for manifest in loaded
            }
            reconstructed_events = evaluate_peak_events(samples)
            if all(item.passed for item in reconstructed_events):
                reconstructed_aggregate = build_scientific_aggregate(
                    checkpoint,
                    samples,
                    reconstructed_events,
                )
        if (
            report.event_evaluations != reconstructed_events
            or report.aggregate != reconstructed_aggregate
        ):
            raise RuntimeError("campaign derived evidence does not reconstruct from ledgers")
    return report


def run_post_horizon_campaign(
    invocation: G2CliArguments,
    command: tuple[NonblankText, ...],
    source_authorization: G2SourceAuthorization,
) -> G2CampaignReport:
    global _LAST_RESOURCE_PREFLIGHT, _MAXIMUM_AGGREGATE_RSS_OBSERVED
    campaign_started_monotonic = monotonic()
    load_frozen_g2_post_horizon_protocol()
    require_source_authorization_unchanged(source_authorization)
    states = require_authoritative_states()
    all_requests = build_hierarchy_requests(states)
    requests = (
        tuple(
            request
            for request in all_requests
            if request.configuration.configuration_id == "n96-h2"
        )
        if invocation.mode == "independent"
        else all_requests
    )
    checkpoint = (
        load_campaign_report(invocation.checkpoint_directory)
        if invocation.checkpoint_directory is not None
        else None
    )
    checkpoint_tree_sha256 = (
        load_campaign_artifact_index(invocation.checkpoint_directory).tree_sha256
        if invocation.checkpoint_directory is not None
        else None
    )
    staging = _new_campaign_staging_directory(invocation.output_directory)
    preflight = observe_resource_preflight(staging.parent, invocation.requested_workers)
    _LAST_RESOURCE_PREFLIGHT = preflight
    if not preflight.passed:
        raise RuntimeError("post-horizon resource preflight failed")
    _MAXIMUM_AGGREGATE_RSS_OBSERVED = preflight.prespawn_process_tree_rss_bytes
    marker = _attempt_marker(
        invocation.mode,
        states,
        preflight,
        source_authorization,
        command,
    )
    marker_path = staging / "attempt.json"
    _write_fsynced(marker_path, marker.model_dump_json().encode("utf-8") + b"\n")
    _fsync_directory(staging)
    address_space_guard_supported = enforce_worker_address_space_limit()
    boundary = G2FilesystemArtifactBoundary(
        staging,
        preflight,
        _sha256_file(marker_path),
        source_authorization,
    )
    manifests = _execute_requests_to_filesystem(
        requests,
        boundary,
        campaign_started_monotonic,
        source_authorization,
    )
    if monotonic() - campaign_started_monotonic > CAMPAIGN_WALL_MAXIMUM_SECONDS:
        raise RuntimeError("post-horizon campaign wall ceiling exceeded")
    require_source_authorization_unchanged(
        source_authorization,
        allowed_untracked_roots=(staging,),
    )
    if checkpoint is not None:
        expected_by_id = {
            manifest.payload.run_id: manifest for manifest in checkpoint.run_manifests
        }
        for manifest in manifests:
            expected = expected_by_id.get(manifest.payload.run_id)
            if expected is None or _manifest_scientific_identity(
                manifest
            ) != _manifest_scientific_identity(expected):
                raise RuntimeError("reintegrated trajectory differs from the checkpoint")
    envelopes = tuple(manifest.payload.envelope for manifest in manifests)
    completed = all(isinstance(envelope, G2CompletedRun) for envelope in envelopes)
    run_resolution = completed and all(
        envelope.resolution_passed for envelope in envelopes if isinstance(envelope, G2CompletedRun)
    )
    event_evaluations: tuple[G2EventEvaluation, ...] = ()
    aggregate: G2ScientificAggregate | None = None
    decision: G2CheckpointDecision | None = None
    if invocation.mode != "independent":
        if run_resolution:
            sample_map: G2SampleMap = {
                (
                    manifest.payload.configuration.configuration_id,
                    manifest.payload.role,
                ): _read_ledger_samples(staging / manifest.payload.run_id)
                for manifest in manifests
            }
            event_evaluations = evaluate_peak_events(sample_map)
            if all(item.passed for item in event_evaluations):
                aggregate = build_scientific_aggregate(staging, sample_map, event_evaluations)
        event_passed = bool(event_evaluations) and all(item.passed for item in event_evaluations)
        aggregate_resolution = aggregate is not None and all(
            (
                all(row.passed for row in aggregate.refinement_rows),
                all(item.passed for item in aggregate.decompositions),
                all(item.comparison.passed for item in aggregate.shared_states),
            )
        )
        resolution = run_resolution and (not event_passed or aggregate_resolution)
        scientific_signs = (
            aggregate is not None
            and aggregate.peak_interiority_passed
            and aggregate.amplification_passed
            and aggregate.decay_passed
            and aggregate.scientific_signs_passed
        )
        if not completed or not resolution:
            status: G2CheckpointStatus = "candidate_resolution_inconclusive"
        elif not event_passed or not scientific_signs:
            status = "candidate_scientific_failed"
        else:
            status = "candidate_scientific_passed"
        decision = G2CheckpointDecision(
            all_runs_completed=completed,
            resolution_passed=resolution,
            event_passed=event_passed,
            scientific_signs_passed=scientific_signs,
            public_reintegration_passed=invocation.mode == "replay",
            status=status,
        )
        if (
            invocation.mode == "replay"
            and checkpoint is not None
            and (
                event_evaluations != checkpoint.event_evaluations
                or aggregate != checkpoint.aggregate
                or checkpoint.decision is None
                or decision.model_dump(exclude={"public_reintegration_passed"})
                != checkpoint.decision.model_dump(exclude={"public_reintegration_passed"})
            )
        ):
            raise RuntimeError("recomputed aggregate differs from the checkpoint")
    else:
        resolution = run_resolution
    campaign_ended_monotonic = monotonic()
    run_resources = tuple(
        envelope.resources
        for envelope in envelopes
        if isinstance(envelope, (G2CompletedRun, G2FailedPrefixRun))
    )
    resource_measurements = G2CampaignResourceMeasurements(
        requested_workers=invocation.requested_workers,
        effective_workers=1,
        process_ids=(os.getpid(),),
        started_monotonic=campaign_started_monotonic,
        ended_monotonic=campaign_ended_monotonic,
        maximum_per_worker_rss_bytes=max(
            (item.maximum_rss_bytes for item in run_resources), default=0
        ),
        maximum_aggregate_rss_bytes=_MAXIMUM_AGGREGATE_RSS_OBSERVED,
        address_space_guard_supported=address_space_guard_supported,
    )
    source_authorization_after = recapture_source_authorization(
        source_authorization,
        allowed_untracked_roots=(staging,),
    )
    report = G2CampaignReport(
        kind="campaign",
        schema_version="g2-post-horizon-campaign-v1",
        mode=invocation.mode,
        plan_sha256=PLAN_SHA256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        run_manifests=manifests,
        event_evaluations=event_evaluations,
        aggregate=aggregate,
        all_runs_completed=completed,
        all_run_resolution_gates_passed=resolution,
        decision=decision,
        public_reintegration_passed=invocation.mode == "replay",
        independent_implementation=False,
        input_checkpoint_tree_sha256=checkpoint_tree_sha256,
        attempt_marker_sha256=_sha256_file(marker_path),
        source_authorization_after=source_authorization_after,
        resources=resource_measurements,
    )
    report_path = staging / CAMPAIGN_REPORT_NAME
    _write_fsynced(report_path, report.model_dump_json().encode("utf-8") + b"\n")
    strict_report = G2CampaignReport.model_validate_json(report_path.read_bytes(), strict=True)
    if strict_report != report:
        raise RuntimeError("strict campaign report reload changed the report")
    _write_campaign_artifact_index(staging, report.attempt_marker_sha256)
    require_source_authorization_unchanged(
        source_authorization,
        allowed_untracked_roots=(staging,),
    )
    _fsync_directory(staging)
    _rename_noreplace(staging, invocation.output_directory)
    _fsync_directory(invocation.output_directory.parent)
    return load_campaign_report(invocation.output_directory)


def _infrastructure_phase(
    error: Exception,
    mode: G2CommandMode,
) -> G2InfrastructurePhase:
    message = str(error).lower()
    if isinstance(error, ValidationError):
        return "schema"
    if isinstance(error, TimeoutError) or "wall" in message or "clock" in message:
        return "wall"
    if isinstance(error, MemoryError) or "rss" in message or "memory" in message:
        return "rss"
    if isinstance(error, (FileExistsError, OSError)):
        return "filesystem"
    if mode == "replay" and ("replay" in message or "reintegrat" in message):
        return "replay"
    if mode == "independent" and "independent" in message:
        return "independent"
    if "hash" in message or "identity" in message or "authoriz" in message:
        return "hash"
    return "preflight"


def publish_infrastructure_invalid_outcome(
    invocation: G2CliArguments,
    command: tuple[NonblankText, ...],
    error: Exception,
    started_monotonic: DiagnosticValue,
    effective_workers: Literal[0, 1],
    source_authorization: G2SourceAuthorization | None,
) -> G2InfrastructureInvalidOutcome:
    destination = invocation.output_directory.parent / (
        f"{invocation.output_directory.name}.infrastructure-invalid"
    )
    partial = invocation.output_directory.parent / (
        f"{invocation.output_directory.name}.infrastructure-invalid.partial"
    )
    if destination.exists() or destination.is_symlink() or partial.exists() or partial.is_symlink():
        raise FileExistsError("infrastructure-invalid outcome path already exists")
    staging = invocation.output_directory.parent / f"{invocation.output_directory.name}.partial"
    sealed_children = tuple(
        G2InfrastructureSealedChild(
            run_id=child.parent.name,
            manifest_sha256=_sha256_file(child),
        )
        for child in sorted(staging.glob(f"*/{RUN_MANIFEST_NAME}"))
        if child.is_file() and not child.is_symlink()
    )
    outcome = G2InfrastructureInvalidOutcome(
        kind="infrastructure_invalid",
        schema_version="g2-post-horizon-infrastructure-invalid-v1",
        mode=invocation.mode,
        phase=_infrastructure_phase(error, invocation.mode),
        error_type=type(error).__name__,
        message=str(error) or type(error).__name__,
        plan_sha256=PLAN_SHA256,
        command=command,
        requested_workers=invocation.requested_workers,
        effective_workers=effective_workers,
        started_monotonic=started_monotonic,
        ended_monotonic=monotonic(),
        source_authorization=source_authorization,
        resource_preflight=_LAST_RESOURCE_PREFLIGHT,
        observed_process_ids=(os.getpid(),) if effective_workers == 1 else (),
        maximum_aggregate_rss_bytes=_MAXIMUM_AGGREGATE_RSS_OBSERVED,
        sealed_children=sealed_children,
        staging_path=str(staging),
        staging_exists=staging.exists(),
        status="infrastructure_invalid",
    )
    partial.mkdir(mode=0o700)
    outcome_path = partial / INFRASTRUCTURE_OUTCOME_NAME
    _write_fsynced(outcome_path, outcome.model_dump_json().encode("utf-8") + b"\n")
    strict = G2InfrastructureInvalidOutcome.model_validate_json(
        outcome_path.read_bytes(), strict=True
    )
    if strict != outcome:
        raise RuntimeError("infrastructure-invalid outcome strict reload changed")
    _fsync_directory(partial)
    _rename_noreplace(partial, destination)
    _fsync_directory(destination.parent)
    return outcome


def run_post_horizon_attempt(
    invocation: G2CliArguments,
    command: tuple[NonblankText, ...],
) -> G2AttemptOutcome:
    global _LAST_RESOURCE_PREFLIGHT, _MAXIMUM_AGGREGATE_RSS_OBSERVED, _WORKER_STARTED
    started_monotonic = monotonic()
    _WORKER_STARTED = False
    _LAST_RESOURCE_PREFLIGHT = None
    _MAXIMUM_AGGREGATE_RSS_OBSERVED = 0
    source_authorization: G2SourceAuthorization | None = None
    try:
        source_authorization = capture_source_authorization()
        return run_post_horizon_campaign(invocation, command, source_authorization)
    except Exception as error:
        effective_workers: Literal[0, 1] = 1 if _WORKER_STARTED else 0
        return publish_infrastructure_invalid_outcome(
            invocation,
            command,
            error,
            started_monotonic,
            effective_workers,
            source_authorization,
        )


def parse_post_horizon_cli_arguments(
    arguments: Sequence[NonblankText] | None = None,
) -> G2CliArguments:
    parser = argparse.ArgumentParser(description="Run the frozen G2 post-horizon hierarchy")
    subparsers = parser.add_subparsers(dest="mode", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("output_directory", type=Path)
    run_parser.add_argument("--workers", dest="requested_workers", type=int, default=1)
    replay_parser = subparsers.add_parser("replay")
    replay_parser.add_argument("checkpoint_directory", type=Path)
    replay_parser.add_argument("output_directory", type=Path)
    replay_parser.add_argument("--workers", dest="requested_workers", type=int, default=1)
    independent_parser = subparsers.add_parser("independent")
    independent_parser.add_argument("checkpoint_directory", type=Path)
    independent_parser.add_argument("output_directory", type=Path)
    independent_parser.add_argument("--workers", dest="requested_workers", type=int, default=1)
    namespace = parser.parse_args(arguments)
    payload = vars(namespace)
    payload.setdefault("checkpoint_directory", None)
    return G2CliArguments.model_validate(payload, strict=True)


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    logging.basicConfig(level=logging.INFO)
    try:
        invocation = parse_post_horizon_cli_arguments(arguments)
        command = tuple(sys.orig_argv if arguments is None else (sys.executable, *arguments))
        outcome = run_post_horizon_attempt(invocation, command)
    except Exception:
        logger.exception("G2 post-horizon infrastructure failure")
        return 2
    if isinstance(outcome, G2InfrastructureInvalidOutcome):
        return 2
    return 0 if outcome.all_run_resolution_gates_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
