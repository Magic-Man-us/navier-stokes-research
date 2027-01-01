from __future__ import annotations

import argparse
import logging
import os
import platform
import shutil
import subprocess
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from hashlib import sha256
from importlib.metadata import version
from math import tau
from multiprocessing import get_context
from pathlib import Path, PurePosixPath
from sys import float_info
from tempfile import mkdtemp
from time import perf_counter
from types import TracebackType
from typing import Literal, Self
from zipfile import ZIP_STORED, ZipFile, ZipInfo

import numpy as np
import pydantic

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)
from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY as NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,
)
from ns_persistence._numerical_bootstrap import (
    NUMPY_IMPORTED_BEFORE_PACKAGE as NUMPY_IMPORTED_BEFORE_PACKAGE,
)
from ns_persistence.diagnostics import (
    advective_cfl,
    build_g1_balance_ledger,
    compute_g1_diagnostic_sample,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import (
    G1_DERIVATIVE_IDENTITY_TOLERANCE,
    G1_DIVERGENCE_TOLERANCE,
    G1_LU_DOERING_CEILING,
    G1_NONLINEAR_DERIVATIVE_MARGIN_FRACTION,
    G1_NONLINEAR_SHELL_FRACTION_MINIMUM,
    G1ArtifactDigest,
    G1CalibrationConfig,
    G1CalibrationPayload,
    G1CalibrationReport,
    G1ComparisonRow,
    G1DiagnosticSample,
    G1FixtureEvidence,
    G1GateVerdict,
    G1IntegrationConfig,
    G1InvariantDefectEvidence,
    G1Provenance,
    G1RefinementRow,
    G1RunLedger,
    G1SampleContext,
    G1Scope,
    G1SpatialRefinementRow,
    G1StateArchiveMetadata,
    G1TemporalRefinementRow,
    G1TerminalDifferenceEvidence,
    ModeNetworkParameters,
    SpectralRunConfig,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArchiveMemberName,
    ArtifactPath,
    AwareTimestamp,
    CommandOutput,
    DealiasConvention,
    DiagnosticValue,
    EvidenceArray,
    EvidenceDirectory,
    ExitCode,
    FourierVelocityField,
    G1GateDirection,
    G1Quantity,
    G1RefinementKind,
    G1ReplayQuantity,
    G1RunKind,
    GatePassedFlag,
    GitRevision,
    HelicitySign,
    InvariantError,
    NonblankText,
    RunStatus,
    Sha256Digest,
    StepIndex,
    WorkerCount,
)

logger = logging.getLogger(__name__)

type G1RunLedgers = tuple[G1RunLedger, ...]
type G1RefinementRows = tuple[G1RefinementRow, ...]

G1_CFL_CEILING = 0.4
STATE_ARCHIVE_SCHEMA_VERSION: Literal["g1-retained-state-archive-v2"] = (
    "g1-retained-state-archive-v2"
)
STATE_ARCHIVE_DTYPE: Literal["complex128-little-endian"] = "complex128-little-endian"
STATE_ARCHIVE_LAYOUT: Literal["saved_state,velocity_component,strict_mask_flat_c_order"] = (
    "saved_state,velocity_component,strict_mask_flat_c_order"
)
STATE_ARCHIVE_FORMAT: Literal["npz-stored-deterministic"] = "npz-stored-deterministic"
RETAINED_MODES_MEMBER: Literal["retained_modes"] = "retained_modes"
SAVED_STEP_INDICES_MEMBER: Literal["saved_step_indices"] = "saved_step_indices"
STATE_MEMBER_PREFIX: Literal["state_"] = "state_"
ZIP_MEMBER_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
CHECKPOINT_RUN_ID: Literal["g1-taylor-green-calibration"] = "g1-taylor-green-calibration"
REPORT_SCHEMA_VERSION: Literal["g1-taylor-green-calibration-v2"] = "g1-taylor-green-calibration-v2"
REPORT_FILENAME = "g1-taylor-green-calibration-report.json"
CONFIG_FILENAME = "g1-taylor-green-calibration-config.json"
LEDGER_FILENAME = "g1-taylor-green-calibration-ledger.md"
HASH_CHUNK_SIZE = 1024 * 1024
PROJECT_ROOT = Path(__file__).resolve().parents[3]

type _G1ReplayBoundary = tuple[DiagnosticValue, DiagnosticValue, G1GateDirection]


class _StrictRunnerModel(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class _G1RunRequest(_StrictRunnerModel):
    config: G1IntegrationConfig
    output_directory: EvidenceDirectory
    artifact_directory: ArtifactPath


class _G1SourceSnapshot(_StrictRunnerModel):
    git_revision: GitRevision
    branch_or_detached: NonblankText
    tags: tuple[NonblankText, ...]
    dirty_paths: tuple[ArtifactPath, ...]
    dirty_artifacts: tuple[G1ArtifactDigest, ...]


class _G1CliArguments(_StrictRunnerModel):
    output_directory: EvidenceDirectory
    worker_count: WorkerCount


class _G1ExecutionIdentity(_StrictRunnerModel):
    checkpoint_artifact_directory: ArtifactPath
    requested_worker_count: WorkerCount
    worker_count: WorkerCount
    timestamp: AwareTimestamp


def frozen_g1_calibration_config() -> G1CalibrationConfig:
    taylor_green_runs = (
        G1IntegrationConfig(
            run_id="g1-tg-n128-h",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=128,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.0025,
            step_count=3200,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-tg-n64-h",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=64,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.0025,
            step_count=3200,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-tg-n64-h2",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=64,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.00125,
            step_count=6400,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-tg-n64-h4",
            run_kind=G1RunKind.TAYLOR_GREEN,
            grid_size=64,
            viscosity=0.01,
            side_length=tau,
            seed=0,
            final_time=8.0,
            time_step=0.000625,
            step_count=12800,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
    )
    inviscid_runs = (
        G1IntegrationConfig(
            run_id="g1-inviscid-h",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.01,
            step_count=20,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-inviscid-h2",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.005,
            step_count=40,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
        G1IntegrationConfig(
            run_id="g1-inviscid-h4",
            run_kind=G1RunKind.INVISCID_ORACLE,
            grid_size=24,
            viscosity=0.0,
            side_length=tau,
            seed=0,
            active_bandwidth=1,
            final_time=0.2,
            time_step=0.0025,
            step_count=80,
            saved_prefix_stride=2,
            absolute_tolerance=1.0e-12,
            relative_tolerance=1.0e-12,
        ),
    )
    return G1CalibrationConfig(
        schema_version="g1-calibration-config-v2",
        taylor_green_source="taylor_green_sin_cos_v1",
        inviscid_network_parameters=ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.2,
            new_mode_energy_share=0.4,
            relative_phase_radians=0.75,
            vertical_helicity=HelicitySign.POSITIVE,
            oblique_helicity=HelicitySign.NEGATIVE,
        ),
        dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
        taylor_green_runs=taylor_green_runs,
        inviscid_runs=inviscid_runs,
        parseval_relative_tolerance=1.0e-10,
        divergence_relative_tolerance=1.0e-12,
        dimensional_floor_fraction=1.0e-14,
        denominator_floor=1.0e-30,
        kinetic_budget_residual_limit=1.0e-2,
        enstrophy_budget_residual_limit=1.0e-2,
        derivative_identity_relative_tolerance=1.0e-10,
        lu_doering_ratio_ceiling=1.0,
        cfl_ceiling=0.4,
        temporal_absolute_factor=1.0e-10,
        temporal_order_minimum=3.5,
        temporal_fine_relative_tolerance=1.0e-4,
        spatial_curve_relative_tolerance=1.0e-3,
        nonlinear_peak_ratio_minimum=1.6,
        nonlinear_derivative_margin_fraction=1.0e-6,
        nonlinear_shell_fraction_minimum=1.0e-2,
        nonlinear_peak_side_interval_count=2,
        initial_shell_squared_radius=3,
        invariant_floor_epsilon_factor=256.0,
    )


class _RetainedStateArchive:
    def __init__(
        self,
        output_directory: EvidenceDirectory,
        artifact_directory: ArtifactPath,
        operators: SpectralOperators,
        config: G1IntegrationConfig,
    ) -> None:
        if output_directory.exists():
            raise FileExistsError(f"G1 evidence directory already exists: {output_directory}")
        output_directory.parent.mkdir(parents=True, exist_ok=True)
        self.config = config
        self.operators = operators
        self.output_directory = output_directory
        self.staging_directory = Path(
            mkdtemp(prefix=f".{output_directory.name}-", dir=output_directory.parent)
        )
        self.archive_name = f"{config.run_id}-retained-states.npz"
        self.metadata_name = f"{config.run_id}-retained-states.json"
        self.archive_path = output_directory / self.archive_name
        self.metadata_path = output_directory / self.metadata_name
        self._staging_archive_path = self.staging_directory / self.archive_name
        self._staging_metadata_path = self.staging_directory / self.metadata_name
        self.archive_artifact_path: ArtifactPath = f"{artifact_directory}/{self.archive_name}"
        self.metadata_artifact_path: ArtifactPath = f"{artifact_directory}/{self.metadata_name}"
        self.retained_mask = operators.dealias_mask
        self.retained_mode_count = int(np.count_nonzero(self.retained_mask))
        self._archive = ZipFile(
            self._staging_archive_path,
            mode="x",
            compression=ZIP_STORED,
            allowZip64=True,
        )
        retained_modes = np.ascontiguousarray(
            operators.mode_numbers[:, self.retained_mask].T,
            dtype=np.dtype("<i8"),
        )
        self._write_array(RETAINED_MODES_MEMBER, retained_modes)
        self._saved_step_indices: list[StepIndex] = []
        self._saved_state_count = 0
        self._closed = False
        self._published = False

    def __enter__(self) -> Self:
        return self

    def write(self, step_index: StepIndex, velocity_hat: FourierVelocityField) -> None:
        if step_index % self.config.saved_prefix_stride:
            raise ValueError("state archive writes only durable even prefixes")
        retained = np.ascontiguousarray(
            velocity_hat[:, self.retained_mask],
            dtype=np.dtype("<c16"),
        )
        self._write_array(f"{STATE_MEMBER_PREFIX}{step_index:08d}", retained)
        self._saved_step_indices.append(step_index)
        self._saved_state_count += 1

    def _write_array(
        self,
        member_name: ArchiveMemberName,
        array: EvidenceArray,
    ) -> None:
        member = ZipInfo(f"{member_name}.npy", date_time=ZIP_MEMBER_TIMESTAMP)
        member.compress_type = ZIP_STORED
        member.create_system = 3
        member.external_attr = 0o600 << 16
        with self._archive.open(member, mode="w", force_zip64=True) as destination:
            np.save(destination, array, allow_pickle=False)

    def close(self, last_saved_step_index: StepIndex) -> G1StateArchiveMetadata:
        if self._closed:
            raise RuntimeError("state archive is already closed")
        self._write_array(
            SAVED_STEP_INDICES_MEMBER,
            np.asarray(self._saved_step_indices, dtype=np.dtype("<i8")),
        )
        self._archive.close()
        with self._staging_archive_path.open("rb") as archive_handle:
            os.fsync(archive_handle.fileno())
        self._closed = True
        metadata = G1StateArchiveMetadata(
            schema_version=STATE_ARCHIVE_SCHEMA_VERSION,
            run_id=self.config.run_id,
            artifact_path=self.archive_artifact_path,
            archive_format=STATE_ARCHIVE_FORMAT,
            grid_size=self.config.grid_size,
            saved_prefix_stride=self.config.saved_prefix_stride,
            last_saved_step_index=last_saved_step_index,
            saved_state_count=self._saved_state_count,
            retained_mode_count=self.retained_mode_count,
            dtype=STATE_ARCHIVE_DTYPE,
            layout=STATE_ARCHIVE_LAYOUT,
            retained_modes_member=RETAINED_MODES_MEMBER,
            saved_step_indices_member=SAVED_STEP_INDICES_MEMBER,
            state_member_prefix=STATE_MEMBER_PREFIX,
            diagnostic_replay_contract="physical-scale-relative-v1",
            diagnostic_replay_relative_tolerance=(self.config.archive_replay_relative_tolerance),
            invariant_replay_epsilon_factor=(self.config.archive_invariant_replay_epsilon_factor),
            maximum_stage_cfl_replay_status="recorded_not_recomputed",
        )
        with self._staging_metadata_path.open("x", encoding="utf-8") as metadata_handle:
            metadata_handle.write(metadata.model_dump_json(indent=2) + "\n")
            metadata_handle.flush()
            os.fsync(metadata_handle.fileno())
        self._fsync_directory(self.staging_directory)
        self.staging_directory.rename(self.output_directory)
        self._fsync_directory(self.output_directory.parent)
        self._published = True
        return metadata

    @staticmethod
    def _fsync_directory(directory: EvidenceDirectory) -> None:
        descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self._closed:
            self._archive.close()
        if not self._published and self.staging_directory.exists():
            shutil.rmtree(self.staging_directory)


def taylor_green_velocity_hat(operators: SpectralOperators) -> FourierVelocityField:
    axis = np.linspace(0.0, operators.config.side_length, operators.grid_size, endpoint=False)
    x = axis[:, None, None]
    y = axis[None, :, None]
    z = axis[None, None, :]
    velocity = np.zeros(operators.velocity_shape, dtype=np.float64)
    velocity[0] = np.sin(x) * np.cos(y) * np.cos(z)
    velocity[1] = -np.cos(x) * np.sin(y) * np.cos(z)
    return operators.project(operators.forward(velocity))


def inviscid_network_velocity_hat(config: G1IntegrationConfig) -> FourierVelocityField:
    generator_config = SpectralRunConfig(
        grid_size=config.grid_size,
        viscosity=0.01,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=config.active_bandwidth,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
    )
    parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.2,
        new_mode_energy_share=0.4,
        relative_phase_radians=0.75,
        vertical_helicity=HelicitySign.POSITIVE,
        oblique_helicity=HelicitySign.NEGATIVE,
    )
    family = minimal_connected_rank_three_family(generator_config, parameters)
    return normalized_mode_network_hat(family)


def initial_velocity_hat(
    config: G1IntegrationConfig,
    operators: SpectralOperators,
) -> FourierVelocityField:
    if config.run_kind is G1RunKind.TAYLOR_GREEN:
        return taylor_green_velocity_hat(operators)
    return inviscid_network_velocity_hat(config)


def _field_is_finite(velocity_hat: FourierVelocityField) -> bool:
    return bool(np.all(np.isfinite(velocity_hat.real)) and np.all(np.isfinite(velocity_hat.imag)))


def run_g1_integration(
    config: G1IntegrationConfig,
    output_directory: EvidenceDirectory,
    artifact_directory: ArtifactPath,
) -> G1RunLedger:
    started = perf_counter()
    integrator = FixedStepIntegratingFactorRK4(config)
    state = initial_velocity_hat(config, integrator.operators)
    initial_cfl = advective_cfl(integrator.operators, state, config.time_step)
    samples = [
        compute_g1_diagnostic_sample(
            integrator.operators,
            state,
            G1SampleContext(
                step_index=0,
                physical_time=0.0,
                maximum_stage_cfl=initial_cfl,
            ),
        )
    ]
    execution_completed = True
    failure_step_index = None
    failure_reason = None
    last_saved_step_index = 0

    with _RetainedStateArchive(
        output_directory,
        artifact_directory,
        integrator.operators,
        config,
    ) as archive:
        archive.write(0, state)
        if initial_cfl > G1_CFL_CEILING:
            execution_completed = False
            failure_step_index = 1
            failure_reason = "initial advective CFL exceeds the frozen ceiling"
        else:
            for step_index in range(1, config.step_count + 1):
                try:
                    with np.errstate(over="raise", invalid="raise", divide="raise"):
                        terminal, stages = integrator.step_with_stages(state)
                    if not all(_field_is_finite(stage) for stage in (*stages, terminal)):
                        raise FloatingPointError("nonfinite RK stage")
                    maximum_stage_cfl = max(
                        advective_cfl(integrator.operators, stage, config.time_step)
                        for stage in stages
                    )
                    if maximum_stage_cfl > G1_CFL_CEILING:
                        raise FloatingPointError("advective CFL exceeds the frozen ceiling")
                    sample = compute_g1_diagnostic_sample(
                        integrator.operators,
                        terminal,
                        G1SampleContext(
                            step_index=step_index,
                            physical_time=step_index * config.time_step,
                            maximum_stage_cfl=maximum_stage_cfl,
                        ),
                    )
                except FloatingPointError as error:
                    execution_completed = False
                    failure_step_index = step_index
                    failure_reason = f"{type(error).__name__}: {error}"
                    logger.error(
                        "G1 integration aborted",
                        extra={"run_id": config.run_id, "step_index": step_index},
                    )
                    break
                state = terminal
                samples.append(sample)
                if step_index % config.saved_prefix_stride == 0:
                    archive.write(step_index, state)
                    last_saved_step_index = step_index
        archive.close(last_saved_step_index)

    largest_even_sample = samples[-1].step_index - samples[-1].step_index % 2
    balances = None
    if config.run_kind is G1RunKind.TAYLOR_GREEN and largest_even_sample >= 2:
        balances = build_g1_balance_ledger(
            config,
            tuple(samples[: largest_even_sample + 1]),
        )
    artifact_paths = tuple(sorted((archive.archive_artifact_path, archive.metadata_artifact_path)))
    archive_sha256 = sha256_file(output_directory / archive.archive_name)
    metadata_sha256 = sha256_file(output_directory / archive.metadata_name)
    ledger = G1RunLedger(
        config=config,
        execution_completed=execution_completed,
        failure_step_index=failure_step_index,
        failure_reason=failure_reason,
        samples=tuple(samples),
        balances=balances,
        artifact_paths=artifact_paths,
        archive_sha256=archive_sha256,
        metadata_sha256=metadata_sha256,
        wall_time_seconds=perf_counter() - started,
    )
    verify_g1_run_archive(ledger, output_directory)
    return ledger


def _require_replay_close(
    quantity: G1ReplayQuantity,
    replayed: DiagnosticValue,
    recorded: DiagnosticValue,
    physical_scale: DiagnosticValue,
    relative_tolerance: DiagnosticValue,
) -> None:
    normalized_error = abs(replayed - recorded) / max(
        abs(replayed),
        abs(recorded),
        physical_scale,
    )
    if normalized_error > relative_tolerance:
        raise RuntimeError(
            f"G1 archive {quantity.value} replay exceeded its physical-scale tolerance"
        )


def _require_optional_replay_close(
    quantity: G1ReplayQuantity,
    replayed: DiagnosticValue | None,
    recorded: DiagnosticValue | None,
    physical_scale: DiagnosticValue,
    relative_tolerance: DiagnosticValue,
) -> None:
    if replayed is None or recorded is None:
        if replayed is not recorded:
            raise RuntimeError(f"G1 archive {quantity.value} presence drifted")
        return
    _require_replay_close(
        quantity,
        replayed,
        recorded,
        physical_scale,
        relative_tolerance,
    )


def _require_replay_gate_stability(
    quantity: G1ReplayQuantity,
    replayed: DiagnosticValue,
    recorded: DiagnosticValue,
    boundary: _G1ReplayBoundary,
    relative_tolerance: DiagnosticValue,
) -> None:
    threshold, physical_scale, direction = boundary
    uncertainty = relative_tolerance * max(abs(replayed), abs(recorded), physical_scale)
    if direction is G1GateDirection.AT_MOST:
        classifications_match = (replayed <= threshold) == (recorded <= threshold)
    else:
        classifications_match = (replayed >= threshold) == (recorded >= threshold)
    if (
        not classifications_match
        or abs(replayed - threshold) <= uncertainty
        or abs(recorded - threshold) <= uncertainty
    ):
        raise RuntimeError(f"G1 archive {quantity.value} replay reached a gate margin")


def _verify_g1_diagnostic_replay(
    run: G1RunLedger,
    replayed: G1DiagnosticSample,
    recorded: G1DiagnosticSample,
) -> None:
    if (
        replayed.step_index != recorded.step_index
        or replayed.physical_time != recorded.physical_time
    ):
        raise RuntimeError("G1 archive diagnostic replay drifted from its accepted step")

    tolerance = run.config.archive_replay_relative_tolerance
    invariant_tolerance = (
        min(
            tolerance,
            run.config.archive_invariant_replay_epsilon_factor * float_info.epsilon,
        )
        if run.config.run_kind is G1RunKind.INVISCID_ORACLE
        else tolerance
    )
    initial = run.samples[0]
    energy_scale = max(replayed.kinetic_energy, recorded.kinetic_energy, initial.kinetic_energy)
    enstrophy_scale = max(replayed.enstrophy, recorded.enstrophy, initial.enstrophy)
    palinstrophy_scale = max(replayed.palinstrophy, recorded.palinstrophy, initial.palinstrophy)
    helicity_scale = (
        abs(initial.helicity)
        if run.config.run_kind is G1RunKind.INVISCID_ORACLE
        else 2.0
        * max(
            (replayed.kinetic_energy * replayed.enstrophy) ** 0.5,
            (recorded.kinetic_energy * recorded.enstrophy) ** 0.5,
        )
    )
    derivative_floor = 1.0e-14 * initial.enstrophy / run.config.final_time
    enstrophy_derivative_scale = max(
        abs(replayed.enstrophy_derivative_fourier),
        abs(recorded.enstrophy_derivative_fourier),
        abs(replayed.vortex_stretching),
        abs(recorded.vortex_stretching),
        run.config.viscosity * max(replayed.palinstrophy, recorded.palinstrophy),
        derivative_floor,
    )
    kinetic_derivative_scale = max(
        abs(replayed.kinetic_energy_derivative),
        abs(recorded.kinetic_energy_derivative),
        2.0 * run.config.viscosity * enstrophy_scale,
        derivative_floor,
    )
    comparisons = (
        (
            G1ReplayQuantity.KINETIC_ENERGY,
            replayed.kinetic_energy,
            recorded.kinetic_energy,
            energy_scale,
            invariant_tolerance,
        ),
        (
            G1ReplayQuantity.ENSTROPHY,
            replayed.enstrophy,
            recorded.enstrophy,
            enstrophy_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.HELICITY,
            replayed.helicity,
            recorded.helicity,
            helicity_scale,
            invariant_tolerance,
        ),
        (
            G1ReplayQuantity.PALINSTROPHY,
            replayed.palinstrophy,
            recorded.palinstrophy,
            palinstrophy_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.VORTEX_STRETCHING,
            replayed.vortex_stretching,
            recorded.vortex_stretching,
            enstrophy_derivative_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.KINETIC_ENERGY_DERIVATIVE,
            replayed.kinetic_energy_derivative,
            recorded.kinetic_energy_derivative,
            kinetic_derivative_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.ENSTROPHY_DERIVATIVE_FOURIER,
            replayed.enstrophy_derivative_fourier,
            recorded.enstrophy_derivative_fourier,
            enstrophy_derivative_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.ENSTROPHY_DERIVATIVE_DIRECT,
            replayed.enstrophy_derivative_direct,
            recorded.enstrophy_derivative_direct,
            enstrophy_derivative_scale,
            tolerance,
        ),
        (
            G1ReplayQuantity.DIVERGENCE_RELATIVE_ERROR,
            replayed.divergence_relative_error,
            recorded.divergence_relative_error,
            G1_DIVERGENCE_TOLERANCE,
            tolerance,
        ),
    )
    for (
        quantity,
        replayed_value,
        recorded_value,
        physical_scale,
        comparison_tolerance,
    ) in comparisons:
        _require_replay_close(
            quantity,
            replayed_value,
            recorded_value,
            physical_scale,
            comparison_tolerance,
        )
    _require_optional_replay_close(
        G1ReplayQuantity.OUTSIDE_INITIAL_SHELL_ENSTROPHY_FRACTION,
        replayed.outside_initial_shell_enstrophy_fraction,
        recorded.outside_initial_shell_enstrophy_fraction,
        1.0,
        tolerance,
    )
    _require_optional_replay_close(
        G1ReplayQuantity.LU_DOERING_RATIO,
        replayed.lu_doering_ratio,
        recorded.lu_doering_ratio,
        G1_LU_DOERING_CEILING,
        tolerance,
    )

    _require_replay_gate_stability(
        G1ReplayQuantity.DIVERGENCE_RELATIVE_ERROR,
        replayed.divergence_relative_error,
        recorded.divergence_relative_error,
        (G1_DIVERGENCE_TOLERANCE, G1_DIVERGENCE_TOLERANCE, G1GateDirection.AT_MOST),
        tolerance,
    )
    if replayed.lu_doering_ratio is not None and recorded.lu_doering_ratio is not None:
        _require_replay_gate_stability(
            G1ReplayQuantity.LU_DOERING_RATIO,
            replayed.lu_doering_ratio,
            recorded.lu_doering_ratio,
            (G1_LU_DOERING_CEILING, G1_LU_DOERING_CEILING, G1GateDirection.AT_MOST),
            tolerance,
        )
    if (
        replayed.outside_initial_shell_enstrophy_fraction is not None
        and recorded.outside_initial_shell_enstrophy_fraction is not None
    ):
        _require_replay_gate_stability(
            G1ReplayQuantity.OUTSIDE_INITIAL_SHELL_ENSTROPHY_FRACTION,
            replayed.outside_initial_shell_enstrophy_fraction,
            recorded.outside_initial_shell_enstrophy_fraction,
            (
                G1_NONLINEAR_SHELL_FRACTION_MINIMUM,
                1.0,
                G1GateDirection.AT_LEAST,
            ),
            tolerance,
        )

    replayed_identity_error = G1CalibrationPayload._derivative_identity_error(run, replayed)
    recorded_identity_error = G1CalibrationPayload._derivative_identity_error(run, recorded)
    _require_replay_gate_stability(
        G1ReplayQuantity.ENSTROPHY_DERIVATIVE_DIRECT,
        replayed_identity_error,
        recorded_identity_error,
        (
            G1_DERIVATIVE_IDENTITY_TOLERANCE,
            1.0,
            G1GateDirection.AT_MOST,
        ),
        tolerance,
    )
    derivative_margin = (
        G1_NONLINEAR_DERIVATIVE_MARGIN_FRACTION * initial.enstrophy / run.config.final_time
    )
    for direction, threshold in (
        (G1GateDirection.AT_LEAST, derivative_margin),
        (G1GateDirection.AT_MOST, -derivative_margin),
    ):
        _require_replay_gate_stability(
            G1ReplayQuantity.ENSTROPHY_DERIVATIVE_FOURIER,
            replayed.enstrophy_derivative_fourier,
            recorded.enstrophy_derivative_fourier,
            (threshold, enstrophy_derivative_scale, direction),
            tolerance,
        )


def verify_g1_run_archive(
    run: G1RunLedger,
    output_directory: EvidenceDirectory,
) -> GatePassedFlag:
    operators = SpectralOperators(run.config)
    metadata_path = output_directory / f"{run.config.run_id}-retained-states.json"
    archive_path = output_directory / f"{run.config.run_id}-retained-states.npz"
    if (
        sha256_file(archive_path) != run.archive_sha256
        or sha256_file(metadata_path) != run.metadata_sha256
    ):
        raise RuntimeError("G1 archive digest drifted from worker-close evidence")
    metadata = G1StateArchiveMetadata.model_validate_json(
        metadata_path.read_text(encoding="utf-8"),
        strict=True,
    )
    artifact_names = {PurePosixPath(path).name for path in run.artifact_paths}
    expected_artifact_names = {archive_path.name, metadata_path.name}
    expected_archive_artifact_path = next(
        path for path in run.artifact_paths if PurePosixPath(path).name == archive_path.name
    )
    expected_last_saved_step = (
        run.samples[-1].step_index - run.samples[-1].step_index % run.config.saved_prefix_stride
    )
    expected_modes = np.ascontiguousarray(
        operators.mode_numbers[:, operators.dealias_mask].T,
        dtype=np.dtype("<i8"),
    )
    if (
        metadata.run_id != run.config.run_id
        or metadata.grid_size != run.config.grid_size
        or metadata.saved_prefix_stride != run.config.saved_prefix_stride
        or metadata.last_saved_step_index != expected_last_saved_step
        or metadata.saved_state_count
        != expected_last_saved_step // run.config.saved_prefix_stride + 1
        or metadata.retained_mode_count != expected_modes.shape[0]
        or metadata.artifact_path != expected_archive_artifact_path
        or metadata.diagnostic_replay_relative_tolerance
        != run.config.archive_replay_relative_tolerance
        or metadata.invariant_replay_epsilon_factor
        != run.config.archive_invariant_replay_epsilon_factor
        or artifact_names != expected_artifact_names
    ):
        raise RuntimeError("G1 archive metadata drifted from run ledger")
    expected_steps = np.arange(
        0,
        expected_last_saved_step + 1,
        run.config.saved_prefix_stride,
        dtype=np.dtype("<i8"),
    )
    expected_members = (
        RETAINED_MODES_MEMBER,
        *(f"{STATE_MEMBER_PREFIX}{int(step):08d}" for step in expected_steps),
        SAVED_STEP_INDICES_MEMBER,
    )
    with np.load(archive_path, allow_pickle=False) as archive:
        if tuple(archive.files) != expected_members:
            raise RuntimeError("G1 archive member schedule drifted")
        if not np.array_equal(archive[RETAINED_MODES_MEMBER], expected_modes):
            raise RuntimeError("G1 archive retained mode numbers drifted")
        if not np.array_equal(archive[SAVED_STEP_INDICES_MEMBER], expected_steps):
            raise RuntimeError("G1 archive saved step indices drifted")
        for step in expected_steps:
            step_index = int(step)
            retained = archive[f"{STATE_MEMBER_PREFIX}{step_index:08d}"]
            if retained.dtype != np.dtype("<c16") or retained.shape != (
                3,
                expected_modes.shape[0],
            ):
                raise RuntimeError("G1 archive retained state shape or dtype drifted")
            reconstructed = np.zeros(operators.velocity_shape, dtype=np.complex128)
            reconstructed[:, operators.dealias_mask] = retained
            recorded_sample = run.samples[step_index]
            try:
                replayed_sample = compute_g1_diagnostic_sample(
                    operators,
                    reconstructed,
                    G1SampleContext(
                        step_index=step_index,
                        physical_time=step_index * run.config.time_step,
                        maximum_stage_cfl=0.0,
                    ),
                )
            except (ArithmeticError, ValueError) as error:
                raise RuntimeError("G1 archive state could not replay diagnostics") from error
            _verify_g1_diagnostic_replay(run, replayed_sample, recorded_sample)
    return True


def _relative_error(
    actual: DiagnosticValue,
    expected: DiagnosticValue,
    floor: DiagnosticValue,
) -> InvariantError:
    return abs(actual - expected) / max(abs(actual), abs(expected), floor)


def _adversarial_cutoff_alias_magnitude(operators: SpectralOperators) -> InvariantError:
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    modes_and_vectors = (
        ((8, 1, 0), np.array([0.5, -4.0, 0.0], dtype=np.complex128)),
        ((8, 0, 1), np.array([0.5, 0.0, -4.0], dtype=np.complex128)),
    )
    for mode, vector in modes_and_vectors:
        index = tuple(component % operators.grid_size for component in mode)
        negative_index = tuple((-component) % operators.grid_size for component in mode)
        velocity_hat[:, index[0], index[1], index[2]] = vector
        velocity_hat[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(
            vector
        )
    target = ((-8) % operators.grid_size, 1, 1)
    coefficient = operators.nonlinear_hat(velocity_hat)[:, target[0], target[1], target[2]]
    return float(np.linalg.norm(coefficient))


def build_g1_fixture_evidence() -> G1FixtureEvidence:
    config = G1IntegrationConfig(
        run_id="g1-fixture",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=24,
        viscosity=0.01,
        side_length=tau,
        seed=0,
        final_time=0.02,
        time_step=0.01,
        step_count=2,
        saved_prefix_stride=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )
    operators = SpectralOperators(config)
    velocity_hat = taylor_green_velocity_hat(operators)
    sample = compute_g1_diagnostic_sample(
        operators,
        velocity_hat,
        G1SampleContext(step_index=0, physical_time=0.0, maximum_stage_cfl=0.0),
    )
    expected_kinetic_energy = np.pi**3
    expected_enstrophy = 3.0 * np.pi**3
    expected_kinetic_derivative = -2.0 * config.viscosity * sample.enstrophy
    derivative_floor = 1.0e-14 * sample.enstrophy / config.final_time
    return G1FixtureEvidence(
        taylor_green_kinetic_energy_relative_error=_relative_error(
            sample.kinetic_energy,
            expected_kinetic_energy,
            1.0e-30,
        ),
        taylor_green_enstrophy_relative_error=_relative_error(
            sample.enstrophy,
            expected_enstrophy,
            1.0e-30,
        ),
        taylor_green_helicity_absolute_error=abs(sample.helicity),
        kinetic_derivative_fixture_relative_error=_relative_error(
            sample.kinetic_energy_derivative,
            expected_kinetic_derivative,
            derivative_floor,
        ),
        enstrophy_derivative_fixture_relative_error=_relative_error(
            sample.enstrophy_derivative_fourier,
            sample.enstrophy_derivative_direct,
            derivative_floor,
        ),
        adversarial_cutoff_alias_magnitude=_adversarial_cutoff_alias_magnitude(operators),
    )


def _sample_quantity(
    sample: G1DiagnosticSample,
    quantity: G1Quantity,
) -> DiagnosticValue:
    if quantity is G1Quantity.KINETIC_ENERGY:
        return sample.kinetic_energy
    if quantity is G1Quantity.ENSTROPHY:
        return sample.enstrophy
    return sample.helicity


def _terminal_refinement(
    runs: tuple[G1RunLedger, G1RunLedger, G1RunLedger],
    quantity: G1Quantity,
) -> G1TemporalRefinementRow:
    coarse, medium, fine = runs
    return G1TemporalRefinementRow(
        refinement_kind=G1RefinementKind.TEMPORAL,
        quantity=quantity,
        coarse_run_id=coarse.config.run_id,
        medium_run_id=medium.config.run_id,
        fine_run_id=fine.config.run_id,
        evidence=G1TerminalDifferenceEvidence.from_values(
            initial_scale=_sample_quantity(coarse.samples[0], quantity),
            coarse_terminal_value=_sample_quantity(coarse.samples[-1], quantity),
            medium_terminal_value=_sample_quantity(medium.samples[-1], quantity),
            fine_terminal_value=_sample_quantity(fine.samples[-1], quantity),
        ),
    )


def _invariant_refinement(
    runs: tuple[G1RunLedger, G1RunLedger, G1RunLedger],
    quantity: G1Quantity,
) -> G1TemporalRefinementRow:
    coarse, medium, fine = runs
    initial_value = _sample_quantity(coarse.samples[0], quantity)
    return G1TemporalRefinementRow(
        refinement_kind=G1RefinementKind.TEMPORAL,
        quantity=quantity,
        coarse_run_id=coarse.config.run_id,
        medium_run_id=medium.config.run_id,
        fine_run_id=fine.config.run_id,
        evidence=G1InvariantDefectEvidence.from_values(
            initial_value=initial_value,
            invariant_scale=abs(initial_value),
            coarse_terminal_value=_sample_quantity(coarse.samples[-1], quantity),
            medium_terminal_value=_sample_quantity(medium.samples[-1], quantity),
            fine_terminal_value=_sample_quantity(fine.samples[-1], quantity),
        ),
    )


def _spatial_refinement(
    reference: G1RunLedger,
    comparison: G1RunLedger,
    quantity: G1Quantity,
    relative_tolerance: DiagnosticValue,
) -> G1SpatialRefinementRow:
    initial_scale = _sample_quantity(reference.samples[0], quantity)
    differences = tuple(
        abs(_sample_quantity(left, quantity) - _sample_quantity(right, quantity))
        / max(
            abs(_sample_quantity(left, quantity)),
            abs(_sample_quantity(right, quantity)),
            1.0e-14 * initial_scale,
        )
        for left, right in zip(reference.samples, comparison.samples, strict=True)
    )
    maximum_difference = max(differences)
    witness_index = differences.index(maximum_difference)
    return G1SpatialRefinementRow(
        refinement_kind=G1RefinementKind.SPATIAL,
        quantity=quantity,
        reference_run_id=reference.config.run_id,
        comparison_run_id=comparison.config.run_id,
        maximum_relative_curve_difference=maximum_difference,
        witness_step_index=witness_index,
        witness_physical_time=reference.samples[witness_index].physical_time,
        relative_tolerance=relative_tolerance,
        passed=maximum_difference <= relative_tolerance,
    )


def build_g1_refinements(
    runs: G1RunLedgers,
    config: G1CalibrationConfig,
) -> G1RefinementRows:
    run_by_id = {run.config.run_id: run for run in runs}
    rows: list[G1RefinementRow] = []
    taylor_green_temporal = tuple(
        run_by_id[run_id] for run_id in ("g1-tg-n64-h", "g1-tg-n64-h2", "g1-tg-n64-h4")
    )
    if all(run.execution_completed for run in taylor_green_temporal):
        temporal_triplet = (
            taylor_green_temporal[0],
            taylor_green_temporal[1],
            taylor_green_temporal[2],
        )
        rows.extend(
            (
                _terminal_refinement(temporal_triplet, G1Quantity.KINETIC_ENERGY),
                _terminal_refinement(temporal_triplet, G1Quantity.ENSTROPHY),
            )
        )
    inviscid = tuple(
        run_by_id[run_id] for run_id in ("g1-inviscid-h", "g1-inviscid-h2", "g1-inviscid-h4")
    )
    if all(run.execution_completed for run in inviscid):
        inviscid_triplet = (inviscid[0], inviscid[1], inviscid[2])
        rows.extend(
            (
                _invariant_refinement(inviscid_triplet, G1Quantity.KINETIC_ENERGY),
                _invariant_refinement(inviscid_triplet, G1Quantity.HELICITY),
            )
        )
    reference = run_by_id["g1-tg-n128-h"]
    comparison = run_by_id["g1-tg-n64-h"]
    if reference.execution_completed and comparison.execution_completed:
        rows.extend(
            (
                _spatial_refinement(
                    reference,
                    comparison,
                    G1Quantity.KINETIC_ENERGY,
                    config.spatial_curve_relative_tolerance,
                ),
                _spatial_refinement(
                    reference,
                    comparison,
                    G1Quantity.ENSTROPHY,
                    config.spatial_curve_relative_tolerance,
                ),
            )
        )
    return tuple(rows)


def derive_g1_verdict(
    config: G1CalibrationConfig,
    fixtures: G1FixtureEvidence,
    runs: G1RunLedgers,
    refinements: G1RefinementRows,
    provenance: G1Provenance,
) -> G1GateVerdict:
    taylor_green_runs = runs[:4]
    main_run = taylor_green_runs[0]
    inviscid_coarse = runs[4]
    completed = all(run.execution_completed for run in runs)
    provenance_digests = {artifact.path: artifact.sha256 for artifact in provenance.artifacts}
    recorded_digests = {
        path: (run.archive_sha256 if PurePosixPath(path).suffix == ".npz" else run.metadata_sha256)
        for run in runs
        for path in run.artifact_paths
    }
    artifact_record_complete = (
        bool(recorded_digests)
        and all(run.artifact_paths for run in runs)
        and all(provenance_digests.get(path) == digest for path, digest in recorded_digests.items())
    )
    refinement_flags = {
        (
            row.refinement_kind,
            row.quantity,
            row.evidence.comparison_kind if isinstance(row, G1TemporalRefinementRow) else "spatial",
        ): row.evidence.passed if isinstance(row, G1TemporalRefinementRow) else row.passed
        for row in refinements
    }
    cfl = completed and all(
        sample.maximum_stage_cfl <= config.cfl_ceiling for run in runs for sample in run.samples
    )
    projected_divergence = completed and all(
        sample.divergence_relative_error <= config.divergence_relative_tolerance
        for run in runs
        for sample in run.samples
    )
    kinetic_budget = completed and all(
        run.balances is not None
        and all(
            prefix.kinetic_energy_residual < config.kinetic_budget_residual_limit
            for prefix in run.balances.prefixes
        )
        for run in taylor_green_runs
    )
    enstrophy_budget = completed and all(
        run.balances is not None
        and all(
            prefix.enstrophy_residual < config.enstrophy_budget_residual_limit
            for prefix in run.balances.prefixes
        )
        for run in taylor_green_runs
    )
    enstrophy_identity = completed and all(
        G1CalibrationPayload._derivative_identity_error(run, sample)
        <= config.derivative_identity_relative_tolerance
        for run in runs
        for sample in run.samples
    )
    lu_doering = completed and all(
        sample.lu_doering_ratio is not None
        and sample.lu_doering_ratio <= config.lu_doering_ratio_ceiling
        for run in taylor_green_runs
        for sample in run.samples
    )
    main_samples = main_run.samples
    saved_indices = range(0, len(main_samples), main_run.config.saved_prefix_stride)
    peak_index = max(saved_indices, key=lambda index: main_samples[index].enstrophy)
    peak_sample = main_samples[peak_index]
    peak_margin_steps = (
        config.nonlinear_peak_side_interval_count * main_run.config.saved_prefix_stride
    )
    derivative_margin = (
        config.nonlinear_derivative_margin_fraction
        * main_samples[0].enstrophy
        / main_run.config.final_time
    )
    interior_peak = main_run.execution_completed and 0 < peak_index < main_run.config.step_count
    sign_change = (
        interior_peak
        and any(
            sample.enstrophy_derivative_fourier >= derivative_margin
            for sample in main_samples[: max(peak_index - peak_margin_steps + 1, 0)]
        )
        and any(
            sample.enstrophy_derivative_fourier <= -derivative_margin
            for sample in main_samples[peak_index + peak_margin_steps :]
        )
    )
    off_shell = (
        peak_sample.outside_initial_shell_enstrophy_fraction is not None
        and peak_sample.outside_initial_shell_enstrophy_fraction
        >= config.nonlinear_shell_fraction_minimum
    )
    initial_inviscid_helicity = inviscid_coarse.samples[0].helicity
    helicity_floor = (
        config.invariant_floor_epsilon_factor
        * float_info.epsilon
        * max(abs(initial_inviscid_helicity), config.denominator_floor)
    )
    taylor_green_parseval = (
        fixtures.taylor_green_kinetic_energy_relative_error <= config.parseval_relative_tolerance
    )
    taylor_green_initial_enstrophy = (
        fixtures.taylor_green_enstrophy_relative_error <= config.parseval_relative_tolerance
    )
    taylor_green_initial_helicity = (
        fixtures.taylor_green_helicity_absolute_error <= config.parseval_relative_tolerance
    )
    kinetic_derivative_identity = (
        fixtures.kinetic_derivative_fixture_relative_error
        <= config.derivative_identity_relative_tolerance
    )
    enstrophy_derivative_identity = (
        fixtures.enstrophy_derivative_fixture_relative_error
        <= config.derivative_identity_relative_tolerance
        and enstrophy_identity
    )
    temporal_kinetic_energy = refinement_flags.get(
        (G1RefinementKind.TEMPORAL, G1Quantity.KINETIC_ENERGY, "terminal_difference"),
        False,
    )
    temporal_enstrophy = refinement_flags.get(
        (G1RefinementKind.TEMPORAL, G1Quantity.ENSTROPHY, "terminal_difference"),
        False,
    )
    spatial_kinetic_energy = refinement_flags.get(
        (G1RefinementKind.SPATIAL, G1Quantity.KINETIC_ENERGY, "spatial"),
        False,
    )
    spatial_enstrophy = refinement_flags.get(
        (G1RefinementKind.SPATIAL, G1Quantity.ENSTROPHY, "spatial"),
        False,
    )
    enstrophy_peak_growth = (
        main_run.execution_completed
        and peak_sample.enstrophy / main_samples[0].enstrophy >= config.nonlinear_peak_ratio_minimum
    )
    inviscid_nonzero_helicity = abs(initial_inviscid_helicity) > helicity_floor
    inviscid_energy_conservation = refinement_flags.get(
        (G1RefinementKind.TEMPORAL, G1Quantity.KINETIC_ENERGY, "invariant_defect"),
        False,
    )
    inviscid_helicity_conservation = refinement_flags.get(
        (G1RefinementKind.TEMPORAL, G1Quantity.HELICITY, "invariant_defect"),
        False,
    )
    numerical_gate_margins = G1CalibrationPayload._numerical_gate_margins_are_clear(
        config,
        fixtures,
        runs,
        refinements,
    )
    components = (
        taylor_green_parseval,
        taylor_green_initial_enstrophy,
        taylor_green_initial_helicity,
        fixtures.adversarial_cutoff_alias_magnitude == 0.0,
        completed,
        cfl,
        projected_divergence,
        kinetic_budget,
        enstrophy_budget,
        kinetic_derivative_identity,
        enstrophy_derivative_identity,
        lu_doering,
        temporal_kinetic_energy,
        temporal_enstrophy,
        spatial_kinetic_energy,
        spatial_enstrophy,
        interior_peak,
        enstrophy_peak_growth,
        sign_change,
        off_shell,
        inviscid_nonzero_helicity,
        inviscid_energy_conservation,
        inviscid_helicity_conservation,
        numerical_gate_margins,
        artifact_record_complete,
    )
    return G1GateVerdict(
        taylor_green_parseval=taylor_green_parseval,
        taylor_green_initial_enstrophy=taylor_green_initial_enstrophy,
        taylor_green_initial_helicity=taylor_green_initial_helicity,
        strict_alias_sentinel=fixtures.adversarial_cutoff_alias_magnitude == 0.0,
        finite_states=completed,
        cfl=cfl,
        projected_divergence=projected_divergence,
        kinetic_energy_budget=kinetic_budget,
        enstrophy_budget=enstrophy_budget,
        kinetic_derivative_identity=kinetic_derivative_identity,
        enstrophy_derivative_identity=enstrophy_derivative_identity,
        lu_doering_tripwire=lu_doering,
        temporal_kinetic_energy=temporal_kinetic_energy,
        temporal_enstrophy=temporal_enstrophy,
        spatial_kinetic_energy=spatial_kinetic_energy,
        spatial_enstrophy=spatial_enstrophy,
        interior_enstrophy_peak=interior_peak,
        enstrophy_peak_growth=enstrophy_peak_growth,
        enstrophy_derivative_sign_change=sign_change,
        off_initial_shell_transfer=off_shell,
        inviscid_nonzero_helicity=inviscid_nonzero_helicity,
        inviscid_energy_conservation=inviscid_energy_conservation,
        inviscid_helicity_conservation=inviscid_helicity_conservation,
        numerical_gate_margins=numerical_gate_margins,
        artifact_record_complete=artifact_record_complete,
        passed=all(components),
    )


def sha256_file(path: EvidenceDirectory) -> Sha256Digest:
    digest = sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def _artifact_digest(
    artifact_path: ArtifactPath,
    actual_path: EvidenceDirectory,
) -> G1ArtifactDigest:
    if actual_path.is_symlink() or not actual_path.is_file():
        raise FileNotFoundError(f"G1 artifact is not a regular file: {actual_path}")
    return G1ArtifactDigest(path=artifact_path, sha256=sha256_file(actual_path))


def _git_output(arguments: tuple[NonblankText, ...]) -> CommandOutput:
    completed = subprocess.run(
        ("git", *arguments),
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def _git_paths(arguments: tuple[NonblankText, ...]) -> tuple[ArtifactPath, ...]:
    output = _git_output(arguments)
    return tuple(path for path in output.split("\0") if path)


def _source_snapshot(
    excluded_prefixes: tuple[ArtifactPath, ...],
) -> _G1SourceSnapshot:
    dirty_candidates = set(_git_paths(("diff", "--name-only", "-z")))
    dirty_candidates.update(_git_paths(("diff", "--cached", "--name-only", "-z")))
    dirty_candidates.update(_git_paths(("ls-files", "--others", "--exclude-standard", "-z")))
    dirty_paths = tuple(
        sorted(
            path
            for path in dirty_candidates
            if "__pycache__" not in PurePosixPath(path).parts
            and not path.endswith(".pyc")
            and not any(
                path == prefix or path.startswith(f"{prefix}/") for prefix in excluded_prefixes
            )
        )
    )
    dirty_artifacts = tuple(
        _artifact_digest(path, PROJECT_ROOT.joinpath(*PurePosixPath(path).parts))
        for path in dirty_paths
    )
    return _G1SourceSnapshot(
        git_revision=_git_output(("rev-parse", "HEAD")).strip(),
        branch_or_detached=_git_output(("rev-parse", "--abbrev-ref", "HEAD")).strip(),
        tags=tuple(sorted(filter(None, _git_output(("tag", "--points-at", "HEAD")).splitlines()))),
        dirty_paths=dirty_paths,
        dirty_artifacts=dirty_artifacts,
    )


def _write_text_file(
    path: EvidenceDirectory,
    content: NonblankText,
) -> None:
    with path.open("x", encoding="utf-8") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())


def _write_comparison_ledger(
    path: EvidenceDirectory,
    runs: G1RunLedgers,
    comparisons: tuple[G1ComparisonRow, ...],
) -> None:
    lines: list[NonblankText] = [
        "# G1 comparison ledger",
        "",
        "`E0` is initial enstrophy. G1 has no optimizer, so optimizer and iterations are `n/a`.",
        "",
        "| run_id | rung | E0 | T | nu | N | dt | dealias | optimizer | iters | "
        "wall | E(T)/E0^1.5 | status |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---|",
    ]
    for run, comparison in zip(runs, comparisons, strict=True):
        initial_enstrophy = run.samples[0].enstrophy
        normalized_terminal = run.samples[-1].enstrophy / initial_enstrophy**1.5
        lines.append(
            "| "
            f"{run.config.run_id} | G1 | {initial_enstrophy:.17g} | "
            f"{run.config.final_time:.17g} | {run.config.viscosity:.17g} | "
            f"{run.config.grid_size} | {run.config.time_step:.17g} | "
            f"{comparison.dealias_convention.value} | n/a | n/a | "
            f"{run.wall_time_seconds:.17g} | {normalized_terminal:.17g} | "
            f"{comparison.status.value} |"
        )
    _write_text_file(path, "\n".join(lines) + "\n")


def _execute_g1_run(request: _G1RunRequest) -> G1RunLedger:
    return run_g1_integration(
        request.config,
        request.output_directory,
        request.artifact_directory,
    )


def require_frozen_numerical_thread_environment() -> GatePassedFlag:
    frozen_values = tuple("1" for _ in NUMERICAL_THREAD_ENVIRONMENT)
    live_values = tuple(
        os.environ.get(variable_name) for variable_name in NUMERICAL_THREAD_ENVIRONMENT
    )
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != frozen_values
        or live_values != frozen_values
    ):
        names = ", ".join(NUMERICAL_THREAD_ENVIRONMENT)
        raise RuntimeError(
            "G1 production requires numerical threads frozen before NumPy import; "
            f"launch with {names} all set to 1"
        )
    return True


def execute_g1_runs(
    config: G1CalibrationConfig,
    staging_directory: EvidenceDirectory,
    artifact_directory: ArtifactPath,
    worker_count: WorkerCount,
) -> G1RunLedgers:
    require_frozen_numerical_thread_environment()
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    configured_runs = (*config.taylor_green_runs, *config.inviscid_runs)
    requests = tuple(
        _G1RunRequest(
            config=run_config,
            output_directory=staging_directory / run_config.run_id,
            artifact_directory=f"{artifact_directory}/{run_config.run_id}",
        )
        for run_config in configured_runs
    )
    maximum_workers = min(worker_count, len(requests))
    with ProcessPoolExecutor(
        max_workers=maximum_workers,
        mp_context=get_context("spawn"),
    ) as executor:
        return tuple(executor.map(_execute_g1_run, requests))


def _staged_artifact_digest(
    artifact_path: ArtifactPath,
    checkpoint_artifact_directory: ArtifactPath,
    staging_directory: EvidenceDirectory,
) -> G1ArtifactDigest:
    relative = PurePosixPath(artifact_path).relative_to(
        PurePosixPath(checkpoint_artifact_directory)
    )
    actual_path = staging_directory.joinpath(*relative.parts)
    return _artifact_digest(artifact_path, actual_path)


def build_g1_provenance(
    snapshot: _G1SourceSnapshot,
    artifacts: tuple[G1ArtifactDigest, ...],
    identity: _G1ExecutionIdentity,
) -> G1Provenance:
    return G1Provenance(
        checkpoint_run_id=CHECKPOINT_RUN_ID,
        checkpoint_artifact_directory=identity.checkpoint_artifact_directory,
        timestamp=identity.timestamp,
        git_revision=snapshot.git_revision,
        branch_or_detached=snapshot.branch_or_detached,
        tags=snapshot.tags,
        dirty_paths=snapshot.dirty_paths,
        python_version=platform.python_version(),
        numpy_version=np.__version__,
        pydantic_version=pydantic.__version__,
        project_version=version("ns-persistence"),
        requested_worker_count=identity.requested_worker_count,
        worker_count=identity.worker_count,
        commands=(
            "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "
            "NUMEXPR_NUM_THREADS=1 uv run python -m "
            "ns_persistence.experiments.g1_taylor_green_calibration "
            f"--output-directory {identity.checkpoint_artifact_directory} "
            f"--workers {identity.requested_worker_count}",
        ),
        artifacts=artifacts,
    )


def verify_g1_report_artifacts(
    report: G1CalibrationReport,
    repository_root: EvidenceDirectory,
) -> GatePassedFlag:
    for artifact in report.payload.provenance.artifacts:
        path = repository_root.joinpath(*PurePosixPath(artifact.path).parts)
        if path.is_symlink() or not path.is_file() or sha256_file(path) != artifact.sha256:
            return False
    return True


def verify_staged_g1_artifacts(
    artifacts: tuple[G1ArtifactDigest, ...],
    staging_directory: EvidenceDirectory,
    checkpoint_artifact_directory: ArtifactPath,
    repository_root: EvidenceDirectory,
) -> GatePassedFlag:
    checkpoint = PurePosixPath(checkpoint_artifact_directory)
    for artifact in artifacts:
        artifact_path = PurePosixPath(artifact.path)
        if artifact_path == checkpoint or checkpoint in artifact_path.parents:
            relative = artifact_path.relative_to(checkpoint)
            path = staging_directory.joinpath(*relative.parts)
        else:
            path = repository_root.joinpath(*artifact_path.parts)
        if path.is_symlink() or not path.is_file() or sha256_file(path) != artifact.sha256:
            return False
    return True


def publish_g1_checkpoint(
    staging_directory: EvidenceDirectory,
    output_directory: EvidenceDirectory,
) -> None:
    staging_directory.rename(output_directory)
    try:
        _RetainedStateArchive._fsync_directory(output_directory.parent)
    except OSError:
        output_directory.rename(staging_directory)
        raise


def _build_report(
    config: G1CalibrationConfig,
    fixtures: G1FixtureEvidence,
    runs: G1RunLedgers,
    refinements: G1RefinementRows,
    provenance: G1Provenance,
) -> G1CalibrationReport:
    comparisons = tuple(G1ComparisonRow.from_run_ledger(run) for run in runs)
    verdict = derive_g1_verdict(config, fixtures, runs, refinements, provenance)
    payload = G1CalibrationPayload(
        scope=G1Scope(
            claim="internally calibrated periodic solver",
            evidence_level="E2",
            clay_door="none",
            classification="calibration",
            equation="unmodified incompressible Navier-Stokes",
            domain="periodic cube [0,2pi)^3",
            dimension=3,
            force="zero",
            continuum_convergence_proved=False,
            singularity_proved=False,
            clay_problem_solved=False,
        ),
        config=config,
        fixtures=fixtures,
        runs=runs,
        refinements=refinements,
        comparisons=comparisons,
        verdict=verdict,
        provenance=provenance,
    )
    return G1CalibrationReport(
        schema_version=REPORT_SCHEMA_VERSION,
        status=RunStatus.PASSED if verdict.passed else RunStatus.FAILED,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )


def run_g1_calibration(
    output_directory: EvidenceDirectory,
    worker_count: WorkerCount,
    timestamp: AwareTimestamp | None = None,
) -> G1CalibrationReport:
    require_frozen_numerical_thread_environment()
    if output_directory.exists():
        raise FileExistsError(f"G1 checkpoint directory already exists: {output_directory}")
    resolved_output = output_directory.resolve()
    try:
        output_relative = resolved_output.relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError as error:
        raise ValueError("G1 checkpoint output must be inside the repository") from error
    output_directory.parent.mkdir(parents=True, exist_ok=True)
    staging_directory = Path(
        mkdtemp(prefix=f".{output_directory.name}-", dir=output_directory.parent)
    )
    staging_relative = staging_directory.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    excluded_prefixes = (output_relative, staging_relative)
    try:
        source_snapshot = _source_snapshot(excluded_prefixes)
        config = frozen_g1_calibration_config()
        fixtures = build_g1_fixture_evidence()
        config_path = staging_directory / CONFIG_FILENAME
        _write_text_file(config_path, config.model_dump_json(indent=2) + "\n")
        effective_worker_count = min(worker_count, 7)
        runs = execute_g1_runs(
            config,
            staging_directory,
            output_relative,
            effective_worker_count,
        )
        for run in runs:
            verify_g1_run_archive(run, staging_directory / run.config.run_id)
        comparisons = tuple(G1ComparisonRow.from_run_ledger(run) for run in runs)
        ledger_path = staging_directory / LEDGER_FILENAME
        _write_comparison_ledger(ledger_path, runs, comparisons)
        if _source_snapshot(excluded_prefixes) != source_snapshot:
            raise RuntimeError("source checkout changed during G1 execution")
        run_artifacts = tuple(
            _staged_artifact_digest(path, output_relative, staging_directory)
            for run in runs
            for path in run.artifact_paths
        )
        expected_run_digests = {
            path: (
                run.archive_sha256 if PurePosixPath(path).suffix == ".npz" else run.metadata_sha256
            )
            for run in runs
            for path in run.artifact_paths
        }
        if any(
            artifact.sha256 != expected_run_digests[artifact.path] for artifact in run_artifacts
        ):
            raise RuntimeError("staged G1 artifact drifted from worker-close digest")
        checkpoint_artifacts = (
            _artifact_digest(f"{output_relative}/{CONFIG_FILENAME}", config_path),
            _artifact_digest(f"{output_relative}/{LEDGER_FILENAME}", ledger_path),
        )
        artifacts = tuple(
            sorted(
                (*run_artifacts, *checkpoint_artifacts, *source_snapshot.dirty_artifacts),
                key=lambda artifact: artifact.path,
            )
        )
        identity = _G1ExecutionIdentity(
            checkpoint_artifact_directory=output_relative,
            requested_worker_count=worker_count,
            worker_count=effective_worker_count,
            timestamp=timestamp or datetime.now(UTC),
        )
        provenance = build_g1_provenance(source_snapshot, artifacts, identity)
        refinements = build_g1_refinements(runs, config)
        report = _build_report(config, fixtures, runs, refinements, provenance)
        report_path = staging_directory / REPORT_FILENAME
        _write_text_file(report_path, report.model_dump_json(indent=2) + "\n")
        replayed = G1CalibrationReport.model_validate_json(
            report_path.read_text(encoding="utf-8"),
            strict=True,
        )
        if replayed != report:
            raise RuntimeError("strict G1 report replay changed the report")
        if _source_snapshot(excluded_prefixes) != source_snapshot:
            raise RuntimeError("source checkout changed before G1 publication")
        if not verify_staged_g1_artifacts(
            report.payload.provenance.artifacts,
            staging_directory,
            output_relative,
            PROJECT_ROOT,
        ):
            raise RuntimeError("staged G1 artifact verification failed")
        _RetainedStateArchive._fsync_directory(staging_directory)
        publish_g1_checkpoint(staging_directory, output_directory)
        return report
    except Exception:
        if staging_directory.exists():
            shutil.rmtree(staging_directory)
        raise


def parse_cli_arguments(
    arguments: Sequence[NonblankText] | None = None,
) -> _G1CliArguments:
    parser = argparse.ArgumentParser(description="Run the frozen G1 Taylor-Green calibration")
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=PROJECT_ROOT / "research" / "runs" / CHECKPOINT_RUN_ID,
    )
    parser.add_argument("--workers", type=int, default=7, dest="worker_count")
    return _G1CliArguments.model_validate(vars(parser.parse_args(arguments)), strict=True)


def report_exit_code(status: RunStatus) -> ExitCode:
    return 0 if status is RunStatus.PASSED else 1


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    logging.basicConfig(level=logging.INFO)
    try:
        cli = parse_cli_arguments(arguments)
        report = run_g1_calibration(cli.output_directory, cli.worker_count)
    except Exception:
        logger.exception("G1 calibration infrastructure failure")
        return 2
    return report_exit_code(report.status)


if __name__ == "__main__":
    raise SystemExit(main())
