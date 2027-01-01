from __future__ import annotations

# The numerical bootstrap must observe the process before NumPy is imported.
# ruff: noqa: I001

import argparse
import json
import logging
import os
import platform
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from hashlib import sha1, sha256
from importlib.metadata import version
from io import BytesIO
from math import sqrt
from pathlib import Path, PurePosixPath
from tempfile import mkdtemp
from time import perf_counter
from typing import Literal
from zipfile import ZIP_STORED, ZipFile, ZipInfo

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
import pydantic
from pydantic import BaseModel, ConfigDict

from ns_persistence.experiments.g2_gradient_oracle import (
    build_g2_fixture_members,
    frozen_g2_gradient_oracle_config,
    publish_g2_checkpoint as _publish_g2_checkpoint,
    read_and_verify_g2_archive,
    sha256_file,
)
from ns_persistence.g2_adjoint_models import (
    G2_ADJOINT_ADJACENT_EPSILONS,
    G2_ADJOINT_AUTHORIZATION_REF,
    G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS,
    G2_ADJOINT_AUTHORIZATION_TAG_NAME,
    G2_ADJOINT_ATTEMPT_MARKER_PATH,
    G2_ADJOINT_CHECKPOINT_DIRECTORY,
    G2_ADJOINT_CONFIG_FILENAME,
    G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID,
    G2_ADJOINT_EPSILONS,
    G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
    G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
    G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256,
    G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH,
    G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256,
    G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS,
    G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
    G2_ADJOINT_GRID_SIZE,
    G2_ADJOINT_H1_LENGTHS,
    G2_ADJOINT_LEDGER_FILENAME,
    G2_ADJOINT_PRIMARY_EPSILON,
    G2_ADJOINT_PRIMARY_SOURCE_LOCKS,
    G2_ADJOINT_PREREGISTRATION_LOCKS,
    G2_ADJOINT_PRODUCTION_COMMAND,
    G2_ADJOINT_PRODUCTION_ROOT,
    G2_ADJOINT_PYTHON_EXECUTABLE,
    G2_ADJOINT_PYCACHE_PREFIX,
    G2_ADJOINT_REPORT_FILENAME,
    G2_ADJOINT_REPLAY_COMMAND,
    G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    G2_ADJOINT_RUN_ID,
    G2_ADJOINT_SCHEDULES,
    G2_ADJOINT_STAGING_DIRECTORY_PREFIX,
    G2_ADJOINT_STRUCTURAL_TOLERANCE,
    G2_ADJOINT_TARGET_ENSTROPHY,
    G2_ADJOINT_UV_CACHE_DIRECTORY,
    G2_ADJOINT_UV_EXECUTABLE,
    G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
    G2_ADJOINT_VIRTUAL_ENV,
    G2_ADJOINT_V1_FINAL_LITERALS_PATH,
    G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_LENGTH,
    G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_SHA256,
    G2_ADJOINT_V1_FINAL_LITERALS_SHA256,
    G2AdjointAcceptedStateDigest,
    G2AdjointAnalyticZeroEvidence,
    G2AdjointAnalyticZeroPrimitives,
    G2AdjointArchivedStructureRetention,
    G2AdjointArchiveEvidence,
    G2AdjointArchiveMember,
    G2AdjointAuthorizationArchivedStructureRetention,
    G2AdjointAuthorizationArtifactGraph,
    G2AdjointAuthorizationAvailableProjectedGradient,
    G2AdjointAuthorizationEvidence,
    G2AdjointAuthorizationGitPreconditions,
    G2AdjointAuthorizationManifest,
    G2AdjointAuthorizationObservation,
    G2AdjointAuthorizationPhysicalArchiveMember,
    G2AdjointAuthorizationProductionCommand,
    G2AdjointAuthorizationPlanLock,
    G2AdjointAuthorizationRawContaminationArchiveMember,
    G2AdjointAuthorizationRawTagIdentity,
    G2AdjointAuthorizationRegeneratedStructureRetention,
    G2AdjointAuthorizationRuntimeLocks,
    G2AdjointAuthorizationRunRow,
    G2AdjointAuthorizationScope,
    G2AdjointAuthorizationSourceFile,
    G2AdjointAuthorizationStructureRecord,
    G2AdjointAuthorizationUnavailableProjectedGradient,
    G2AdjointAttemptMarker,
    G2AdjointAvailableProjectedGradient,
    G2AdjointCategoricalCoefficientEvidence,
    G2AdjointCategoricalCoefficientPrimitives,
    G2AdjointConfig,
    G2AdjointEnvironmentValue,
    G2AdjointEvidenceFactory,
    G2AdjointExactTargetPrimitives,
    G2AdjointExactTargetEvidence,
    G2AdjointFieldIdentityEvidence,
    G2AdjointFieldArchiveLink,
    G2AdjointFieldIdentityPrimitives,
    G2AdjointFileDigest,
    G2AdjointFiniteDifferenceFamily,
    G2AdjointFiniteDifferenceFamilyPrimitives,
    G2AdjointFiniteDifferenceSample,
    G2AdjointFiniteDifferenceSamplePrimitives,
    G2AdjointFinalLiteralCandidate,
    G2AdjointFinalLiteralGraph,
    G2AdjointFinalLiteralSerialization,
    G2AdjointFinalLiteralAuthority,
    G2AdjointGate8AFixtureArchiveEvidence,
    G2AdjointGate8AFixtureArchiveMember,
    G2AdjointGateVerdict,
    G2AdjointGitStatusSnapshot,
    G2AdjointGradientNonvacuityEvidence,
    G2AdjointGradientNonvacuityPrimitives,
    G2AdjointGramEvidence,
    G2AdjointGramPrimitives,
    G2AdjointIntegrationConfig,
    G2AdjointLedgerDocument,
    G2AdjointLedgerRow,
    G2AdjointNormalizedDirectionEvidence,
    G2AdjointNormalizedDirectionPrimitives,
    G2AdjointPairingEvidence,
    G2AdjointPairingPrimitives,
    G2AdjointPairingPrimitivesInput,
    G2AdjointPayload,
    G2AdjointProbeEvidence,
    G2AdjointProbePrimitives,
    G2AdjointProcessEvidence,
    G2AdjointProjectedGradientAvailability,
    G2AdjointProjectedGradientAvailabilityPrimitives,
    G2AdjointProjectedGradientFields,
    G2AdjointRawTangentFields,
    G2AdjointRegeneratedOnlyStructureRetention,
    G2AdjointProvenance,
    G2AdjointReport,
    G2AdjointRetractionDerivativePrimitives,
    G2AdjointRetractionDerivativeSample,
    G2AdjointRetractionEndpointEvidence,
    G2AdjointRetractionEndpointPrimitives,
    G2AdjointRetractionEvidence,
    G2AdjointRetractionPrimitives,
    G2AdjointReverseStepDigest,
    G2AdjointRieszEvidence,
    G2AdjointRieszPrimitives,
    G2AdjointRunLedgerRow,
    G2AdjointScheduleWallTime,
    G2AdjointScientificEvidence,
    G2AdjointScope,
    G2AdjointSourceLock,
    G2AdjointSourceSnapshot,
    G2AdjointStructureEvidence,
    G2AdjointStructureCoordinate,
    G2AdjointStructurePrimitives,
    G2AdjointStructureRetention,
    G2AdjointSupportArtifact,
    G2AdjointTangencyEvidence,
    G2AdjointTangencyPrimitives,
    G2AdjointTerminalEnstrophyEvidence,
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryEndpointAnchor,
    G2AdjointV1PreservationLocks,
    G2AdjointV1FinalLiteralCandidate,
)
from ns_persistence.g2_models import (
    G2_CHECKPOINT_ARTIFACT_DIRECTORY,
    G2_FIXTURE_ARCHIVE_FILENAME,
    G2ArchiveEvidence,
    G2ArchiveMember,
    G2GradientOracleReport,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import ModeNetworkParameters
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArtifactPath,
    AwareTimestamp,
    BinaryContent,
    CommandOutput,
    Enstrophy,
    EvidenceDirectory,
    ExitCode,
    FiniteDifferenceEpsilon,
    FourierVelocityField,
    G2AdjointAnalyticZeroKind,
    G2AdjointArchiveMemberDisposition,
    G2AdjointArchiveMemberName,
    G2AdjointDirectionId,
    G2AdjointDirectionRole,
    G2AdjointExactTargetKind,
    G2AdjointFieldIdentityKind,
    G2AdjointFiniteDifferenceKind,
    G2AdjointFixtureId,
    G2AdjointGateId,
    G2AdjointGitCommitEpoch,
    G2AdjointLengthScale,
    G2AdjointPairingKind,
    G2AdjointProbeRole,
    G2AdjointRunId,
    G2AdjointRunStatus,
    G2AdjointStructureArchiveRole,
    G2AdjointStructureId,
    G2AdjointStructureRetentionKind,
    G2AdjointStructureRole,
    G2AdjointTrajectoryEndpointKind,
    GatePassedFlag,
    GitRevision,
    HelicitySign,
    NonblankText,
    Sha256Digest,
    StepIndex,
)

type G2AdjointFieldMember = tuple[
    G2AdjointArchiveMemberName,
    G2AdjointArchiveMemberDisposition,
    FourierVelocityField,
]
type G2AdjointFieldMembers = tuple[G2AdjointFieldMember, ...]
type G2AdjointAuthorizationArchiveMemberProjection = (
    G2AdjointAuthorizationPhysicalArchiveMember
    | G2AdjointAuthorizationRawContaminationArchiveMember
)
type G2AdjointAuthorizationAvailabilityProjection = (
    G2AdjointAuthorizationAvailableProjectedGradient
    | G2AdjointAuthorizationUnavailableProjectedGradient
)
type G2AdjointStructureFieldName = NonblankText
type G2Gate8AFieldMembers = tuple[tuple[NonblankText, FourierVelocityField], ...]
type G2AdjointSupportRole = Literal[
    "attempt_marker",
    "config",
    "fixtures",
    "results",
    "ledger",
]

logger = logging.getLogger(__name__)

_G2_ADJOINT_PREREGISTRATION_PATHS: tuple[ArtifactPath, ...] = (
    "private-plans/g2-adjoint-manifold-gate.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-1.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-2.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-3.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-4.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-5.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-6.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-7.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-8.md",
    "private-plans/g2-adjoint-manifold-v2-gate.md",
)
_G2_ADJOINT_V2_SOURCE_CLOSURE_ADDITIONS: tuple[ArtifactPath, ...] = (
    "private-plans/g2-adjoint-manifold-v2-final-literals.md",
    "private-plans/g2-adjoint-manifold-v2-gate.md",
    "research/g2-gate8b-v1-production-invalid.md",
    "research/runs/g2-adjoint-manifold-v1-attempt.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-config.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-fixtures.npz",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-ledger.md",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-report.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-results.npz",
)

ARCHIVE_FORMAT: Literal["npz-stored-deterministic"] = "npz-stored-deterministic"
if (
    G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256 is None
    or G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256 is None
    or G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH is None
):
    raise RuntimeError("Gate 8B final-literal authority is not compiled")
G2_ADJOINT_FINAL_LITERAL_AUTHORITY = G2AdjointFinalLiteralAuthority(
    path=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
    amendment_sha256=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256,
    payload_sha256=G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256,
    payload_length=G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH,
)
ARCHIVE_DTYPE = np.dtype("<c16")
ARCHIVE_DTYPE_NAME: Literal["<c16"] = "<c16"
ARCHIVE_LAYOUT: Literal["component,kx_index,ky_index,kz_index"] = (
    "component,kx_index,ky_index,kz_index"
)
ARCHIVE_INDEX_ORDER: Literal["numpy_fftfreq"] = "numpy_fftfreq"
ARCHIVE_CONTIGUITY: Literal["C"] = "C"
FINAL_LITERALS_JSON_FENCE_OPEN: BinaryContent = b"```json\n"
FINAL_LITERALS_JSON_FENCE_CLOSE: BinaryContent = b"```\n"
AUTHORIZATION_ARCHIVE_SHAPE: tuple[
    Literal[3],
    Literal[32],
    Literal[32],
    Literal[32],
] = (3, 32, 32, 32)
ZIP_MEMBER_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ZIP_EXTERNAL_ATTRIBUTES = 0o600 << 16
ZIP64_VERSION = 45
HASH_CHUNK_SIZE = 1024 * 1024
PROJECT_ROOT = Path(__file__).resolve().parents[3]
PYCACHE_PREFIX = Path(G2_ADJOINT_PYCACHE_PREFIX)
ATTEMPT_MARKER_PATH = Path(G2_ADJOINT_ATTEMPT_MARKER_PATH)
CANONICAL_CHECKPOINT = Path(G2_ADJOINT_CHECKPOINT_DIRECTORY)
GATE8A_FIXTURE_ARCHIVE = Path(
    G2_CHECKPOINT_ARTIFACT_DIRECTORY,
    G2_FIXTURE_ARCHIVE_FILENAME,
)


class _StrictRunnerModel(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class G2AdjointStructureField(_StrictRunnerModel):
    structure_id: G2AdjointStructureId
    coordinate: G2AdjointStructureCoordinate
    retention: G2AdjointStructureRetention
    field: FourierVelocityField


type G2AdjointStructureFields = tuple[G2AdjointStructureField, ...]


class _CliArguments(_StrictRunnerModel):
    output_directory: EvidenceDirectory | None
    replay_checkpoint: EvidenceDirectory | None
    render_final_literals: GatePassedFlag
    render_authorization_candidate: GatePassedFlag


type _GitArguments = tuple[NonblankText, ...]
type _GitReturnCode = int


class _GitCommandRequest(_StrictRunnerModel):
    repository_root: EvidenceDirectory
    arguments: _GitArguments
    accepted_return_codes: tuple[_GitReturnCode, ...] = (0,)
    stdin: BinaryContent = b""


class _GitCommandResult(_StrictRunnerModel):
    stdout: BinaryContent
    stderr: BinaryContent
    return_code: _GitReturnCode


class _G2AdjointAuthorizationObservationRequest(_StrictRunnerModel):
    repository_root: EvidenceDirectory
    owned_paths: tuple[ArtifactPath, ...] = ()


class _G2AdjointProductionObservationRequest(_StrictRunnerModel):
    repository_root: EvidenceDirectory
    output_directory: EvidenceDirectory
    owned_paths: tuple[ArtifactPath, ...] = ()


class _G2AdjointPublicationRequest(_StrictRunnerModel):
    staging_directory: EvidenceDirectory
    output_directory: EvidenceDirectory
    report: G2AdjointReport
    marker_path: EvidenceDirectory
    report_sha256: Sha256Digest
    authorization: G2AdjointAuthorizationEvidence


class _G2AdjointV1ManifestProjection(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True, validate_default=True)

    schema_version: Literal["g2-adjoint-manifold-production-authorization-v1"]
    run_id: Literal["g2-adjoint-manifold-v1"]
    target_commit: GitRevision
    authorization_ref: Literal["refs/tags/g2-adjoint-manifold-v1-production-authorization"]
    authorization_tag_name: Literal["g2-adjoint-manifold-v1-production-authorization"]
    final_literals_amendment_path: Literal["private-plans/g2-adjoint-manifold-gate-amendment-8.md"]
    final_literals_amendment_sha256: Sha256Digest
    source_closure_sha256: Sha256Digest


DANGEROUS_GIT_ENVIRONMENT_NAMES = (
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_CONFIG",
    "GIT_CONFIG_COUNT",
    "GIT_CONFIG_GLOBAL",
    "GIT_CONFIG_NOSYSTEM",
    "GIT_CONFIG_PARAMETERS",
    "GIT_CONFIG_SYSTEM",
    "GIT_DIR",
    "GIT_GRAFT_FILE",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_NO_REPLACE_OBJECTS",
    "GIT_OBJECT_DIRECTORY",
    "GIT_REPLACE_REF_BASE",
    "GIT_WORK_TREE",
)
DANGEROUS_GIT_ENVIRONMENT_PREFIXES = ("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")
DANGEROUS_GIT_CONFIG_KEYS = (
    "core.alternaterefscommand",
    "core.fsmonitor",
    "core.worktree",
    "extensions.worktreeconfig",
)


class G2AdjointForwardTrajectory(_StrictRunnerModel):
    states: tuple[FourierVelocityField, ...]
    tangents: tuple[FourierVelocityField, ...]


class G2AdjointReverseTrajectory(_StrictRunnerModel):
    covectors: tuple[FourierVelocityField, ...]
    recomputed_terminals: tuple[FourierVelocityField, ...]
    digest: G2AdjointTrajectoryDigest


class G2AdjointUnitShearControl(_StrictRunnerModel):
    forward: G2AdjointForwardTrajectory
    reverse: G2AdjointReverseTrajectory
    field_identity: G2AdjointFieldIdentityEvidence
    exact_target: G2AdjointExactTargetEvidence


class G2AdjointShearControls(_StrictRunnerModel):
    unit: G2AdjointUnitShearControl
    analytic_zeros: tuple[
        G2AdjointAnalyticZeroEvidence,
        G2AdjointAnalyticZeroEvidence,
        G2AdjointAnalyticZeroEvidence,
        G2AdjointAnalyticZeroEvidence,
    ]
    exact_targets: tuple[
        G2AdjointExactTargetEvidence,
        G2AdjointExactTargetEvidence,
        G2AdjointExactTargetEvidence,
        G2AdjointExactTargetEvidence,
        G2AdjointExactTargetEvidence,
    ]


class G2AdjointProbeConstruction(_StrictRunnerModel):
    raw_projected: FourierVelocityField
    probe: FourierVelocityField
    evidence: G2AdjointProbeEvidence


class G2AdjointDirectionConstructionRequest(_StrictRunnerModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    source_member_name: G2AdjointArchiveMemberName
    direction_member_name: G2AdjointArchiveMemberName
    source_tangent: FourierVelocityField


class G2AdjointDirectionConstruction(_StrictRunnerModel):
    direction: FourierVelocityField
    evidence: G2AdjointNormalizedDirectionEvidence


class G2AdjointH1Fields(_StrictRunnerModel):
    riesz_gradient: FourierVelocityField
    riesz_normal: FourierVelocityField
    projected_gradient: FourierVelocityField
    retraction_derivative: FourierVelocityField


class G2AdjointGeometryFields(_StrictRunnerModel):
    length_scale: G2AdjointLengthScale
    riesz_gradient: FourierVelocityField
    riesz_normal: FourierVelocityField
    projected_gradient: FourierVelocityField
    retraction_derivative: FourierVelocityField
    field_evidence: G2AdjointProjectedGradientFields
    availability: G2AdjointProjectedGradientAvailability
    normalized: G2AdjointDirectionConstruction | None


class G2AdjointScheduleScience(_StrictRunnerModel):
    pairings: tuple[G2AdjointPairingEvidence, ...]
    tangencies: tuple[G2AdjointTangencyEvidence, ...]
    riesz_identities: tuple[G2AdjointRieszEvidence, ...]
    field_identities: tuple[G2AdjointFieldIdentityEvidence, ...]
    analytic_zero_controls: tuple[G2AdjointAnalyticZeroEvidence, ...]
    projected_gradient_nonvacuities: tuple[G2AdjointGradientNonvacuityEvidence, ...]
    retractions: tuple[G2AdjointRetractionEvidence, ...]
    finite_differences: tuple[G2AdjointFiniteDifferenceFamily, ...]
    exact_targets: tuple[G2AdjointExactTargetEvidence, ...]
    terminal_enstrophy: G2AdjointTerminalEnstrophyEvidence


class G2AdjointScienceFixtures(_StrictRunnerModel):
    archived_shear: FourierVelocityField
    sparse_sine: FourierVelocityField
    sparse_cosine: FourierVelocityField
    probe: G2AdjointProbeConstruction


class G2AdjointLocalStepFields(_StrictRunnerModel):
    step_index: StepIndex
    tangent_terminal: FourierVelocityField
    initial_covector: FourierVelocityField


class G2AdjointScheduleNumerics(_StrictRunnerModel):
    integration: G2AdjointIntegrationConfig
    forward: G2AdjointForwardTrajectory
    arbitrary_reverse: G2AdjointReverseTrajectory
    objective_reverse: G2AdjointReverseTrajectory
    local_step_fields: tuple[G2AdjointLocalStepFields, G2AdjointLocalStepFields]
    unit_shear: G2AdjointUnitShearControl
    geometries: tuple[G2AdjointGeometryFields, G2AdjointGeometryFields]
    raw_retraction_tangent: FourierVelocityField
    raw_direction: G2AdjointDirectionConstruction
    wall_time: float


class G2AdjointNumericalGraph(_StrictRunnerModel):
    gate8a_fixtures: G2Gate8AFieldMembers
    fixture_members: G2AdjointFieldMembers
    schedules: tuple[
        G2AdjointScheduleNumerics,
        G2AdjointScheduleNumerics,
        G2AdjointScheduleNumerics,
    ]
    structure_fields: G2AdjointStructureFields
    result_members: G2AdjointFieldMembers


class G2AdjointScientificComputation(_StrictRunnerModel):
    evidence: G2AdjointScientificEvidence
    wall_times: tuple[
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
    ]


class _ReportAssembly(_StrictRunnerModel):
    config: G2AdjointConfig
    marker: G2AdjointAttemptMarker
    preflight: G2AdjointSourceSnapshot
    prepublication: G2AdjointSourceSnapshot
    final_snapshot: G2AdjointSourceSnapshot
    authorization_preflight: G2AdjointAuthorizationObservation
    authorization_prepublication: G2AdjointAuthorizationObservation
    staging: ArtifactPath
    archives: tuple[G2AdjointArchiveEvidence, G2AdjointArchiveEvidence]
    gate8a_dependency: G2AdjointGate8AFixtureArchiveEvidence
    evidence: G2AdjointScientificEvidence
    trajectory_digests: tuple[
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
    ]
    wall_times: tuple[
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
    ]
    artifacts: tuple[
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
    ]
    process: G2AdjointProcessEvidence


def _frozen_integrations() -> tuple[
    G2AdjointIntegrationConfig,
    G2AdjointIntegrationConfig,
    G2AdjointIntegrationConfig,
]:
    integrations = (
        _adjoint_integration_config(*G2_ADJOINT_SCHEDULES[0]),
        _adjoint_integration_config(*G2_ADJOINT_SCHEDULES[1]),
        _adjoint_integration_config(*G2_ADJOINT_SCHEDULES[2]),
    )
    return integrations


def _adjoint_integration_config(
    run_id: G2AdjointRunId,
    time_step: float,
    step_count: int,
) -> G2AdjointIntegrationConfig:
    return G2AdjointIntegrationConfig(
        run_id=run_id,
        grid_size=G2_ADJOINT_GRID_SIZE,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=G2_ADJOINT_STRUCTURAL_TOLERANCE,
        relative_tolerance=G2_ADJOINT_STRUCTURAL_TOLERANCE,
        final_time=0.02,
        time_step=time_step,
        step_count=step_count,
    )


def frozen_g2_adjoint_config() -> G2AdjointConfig:
    integrations = _frozen_integrations()
    return G2AdjointConfig(
        schema_version="g2-adjoint-manifold-config-v2",
        run_id=G2_ADJOINT_RUN_ID,
        dealias_convention=frozen_g2_gradient_oracle_config().dealias_convention,
        integrations=integrations,
        finite_difference_epsilons=G2_ADJOINT_EPSILONS,
        primary_epsilon=G2_ADJOINT_PRIMARY_EPSILON,
        adjacent_epsilons=G2_ADJOINT_ADJACENT_EPSILONS,
        h1_length_scales=G2_ADJOINT_H1_LENGTHS,
        target_enstrophy=G2_ADJOINT_TARGET_ENSTROPHY,
        probe_parameters=ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.45,
            new_mode_energy_share=0.30,
            relative_phase_radians=1.75,
            vertical_helicity=HelicitySign.POSITIVE,
            oblique_helicity=HelicitySign.POSITIVE,
        ),
        retained_gate8a_fixture_archive_sha256=G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS[3][1],
        retained_gate8a_report_sha256=G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS[5][1],
        retained_gate8a_payload_sha256=(
            "a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec"
        ),
        semantic_replay_relative_tolerance=1.0e-12,
        raw_scientific_stability_radius=1.0e-14,
        structural_tolerance=1.0e-12,
        pairing_tolerance=1.0e-12,
        trajectory_pairing_tolerance=1.0e-11,
        primary_finite_difference_tolerance=1.0e-6,
        adjacent_finite_difference_tolerance=1.0e-5,
        retraction_primary_tolerance=1.0e-8,
        retraction_adjacent_tolerance=1.0e-7,
        nondegeneracy_minimum=1.0e-10,
        gram_separation_minimum=1.0e-6,
        nonvacuity_minimum=1.0e-10,
    )


def _canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=ARCHIVE_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _field_digest(field: FourierVelocityField) -> Sha256Digest:
    return sha256(field.tobytes(order="C")).hexdigest()


def _is_bitwise_positive_zero(coefficients: FourierVelocityField) -> GatePassedFlag:
    canonical = np.ascontiguousarray(coefficients, dtype=ARCHIVE_DTYPE)
    return canonical.tobytes(order="C") == np.zeros_like(canonical).tobytes(order="C")


def real_norm(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> float:
    return sqrt(max(operators.energy_inner_product(field, field), 0.0))


def enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> Enstrophy:
    curl = operators.curl_hat(operators.project(field))
    return 0.5 * operators.energy_inner_product(curl, curl)


def _direct_projected_enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> Enstrophy:
    curl = operators.curl_hat(field)
    return 0.5 * operators.energy_inner_product(curl, curl)


def _archived_structure_field(
    structure_id: G2AdjointStructureId,
    coordinate: G2AdjointStructureCoordinate,
    archive_role: G2AdjointStructureArchiveRole,
    member_name: G2AdjointArchiveMemberName,
    field: FourierVelocityField,
) -> G2AdjointStructureField:
    digest = _field_digest(field)
    return G2AdjointStructureField(
        structure_id=structure_id,
        coordinate=coordinate,
        retention=G2AdjointArchivedStructureRetention(
            retention=G2AdjointStructureRetentionKind.ARCHIVED,
            archive_role=archive_role,
            member_name=member_name,
            member_byte_sha256=digest,
        ),
        field=field,
    )


def _regenerated_structure_field(
    structure_id: G2AdjointStructureId,
    coordinate: G2AdjointStructureCoordinate,
    field: FourierVelocityField,
) -> G2AdjointStructureField:
    return G2AdjointStructureField(
        structure_id=structure_id,
        coordinate=coordinate,
        retention=G2AdjointRegeneratedOnlyStructureRetention(
            retention=G2AdjointStructureRetentionKind.REGENERATED_ONLY,
        ),
        field=field,
    )


def structure_evidence(
    operators: SpectralOperators,
    structure: G2AdjointStructureField,
) -> G2AdjointStructureEvidence:
    field = structure.field
    if (
        field.shape != (3, 32, 32, 32)
        or field.dtype.str != ARCHIVE_DTYPE.str
        or not field.flags.c_contiguous
    ):
        raise ValueError("Gate 8B structural field shape, dtype, or layout drifted")
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(field)
    physical = np.fft.ifftn(field, axes=(-3, -2, -1)) * operators.grid_size**3
    zero_mean_coefficients = field[:, 0, 0, 0]
    outside_mask_coefficients = field[:, ~operators.dealias_mask]
    return G2AdjointEvidenceFactory.structure(
        G2AdjointStructurePrimitives(
            structure_id=structure.structure_id,
            coordinate=structure.coordinate,
            coefficient_byte_sha256=_field_digest(field),
            retention=structure.retention,
            field_norm=real_norm(operators, field),
            divergence_numerator_norm=divergence_numerator,
            divergence_denominator_norm=divergence_denominator,
            hermitian_numerator_norm=float(np.max(np.abs(physical.imag))),
            hermitian_denominator_norm=float(np.max(np.abs(physical.real))),
            zero_mean_maximum=float(np.max(np.abs(zero_mean_coefficients))),
            outside_mask_maximum=float(np.max(np.abs(outside_mask_coefficients))),
            zero_mean_exact=_is_bitwise_positive_zero(zero_mean_coefficients),
            outside_mask_exact=_is_bitwise_positive_zero(outside_mask_coefficients),
            shape=(3, 32, 32, 32),
            dtype=ARCHIVE_DTYPE_NAME,
            layout="C",
        )
    )


def terminal_enstrophy_covector(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> FourierVelocityField:
    projected = operators.project(field)
    return _canonical_field(operators.project(operators.wave_number_squared * projected))


def h1_riesz_inverse(
    operators: SpectralOperators,
    covector: FourierVelocityField,
    length_scale: G2AdjointLengthScale,
) -> FourierVelocityField:
    multiplier = 1.0 + length_scale**2 * operators.wave_number_squared
    return _canonical_field(operators.project(covector) / multiplier)


def h1_apply(
    operators: SpectralOperators,
    field: FourierVelocityField,
    length_scale: G2AdjointLengthScale,
) -> FourierVelocityField:
    multiplier = 1.0 + length_scale**2 * operators.wave_number_squared
    return _canonical_field(operators.project(multiplier * operators.project(field)))


def retraction_derivative(
    operators: SpectralOperators,
    base: FourierVelocityField,
    direction: FourierVelocityField,
) -> FourierVelocityField:
    projected_base = operators.project(base)
    projected_direction = operators.project(direction)
    normal = terminal_enstrophy_covector(operators, projected_base)
    base_enstrophy = enstrophy(operators, projected_base)
    if not np.isfinite(base_enstrophy) or base_enstrophy <= 0.0:
        raise ValueError("Gate 8B retraction derivative requires positive finite enstrophy")
    coefficient = operators.energy_inner_product(normal, projected_direction) / (
        2.0 * base_enstrophy
    )
    return _canonical_field(operators.project(projected_direction - coefficient * projected_base))


def retract_to_enstrophy(
    operators: SpectralOperators,
    base: FourierVelocityField,
    displacement: FourierVelocityField,
) -> FourierVelocityField:
    candidate = operators.project(base + displacement)
    candidate_enstrophy = enstrophy(operators, candidate)
    if not np.isfinite(candidate_enstrophy) or candidate_enstrophy <= 0.0:
        raise ValueError("Gate 8B retraction requires positive finite endpoint enstrophy")
    return _canonical_field(
        operators.project(sqrt(G2_ADJOINT_TARGET_ENSTROPHY / candidate_enstrophy) * candidate)
    )


def normalize_tangent_enstrophy(
    operators: SpectralOperators,
    direction: FourierVelocityField,
) -> FourierVelocityField:
    projected = _canonical_field(operators.project(direction))
    direction_enstrophy = _direct_projected_enstrophy(operators, projected)
    if not np.isfinite(direction_enstrophy) or direction_enstrophy <= 0.0:
        raise ValueError("Gate 8B tangent normalization requires positive finite enstrophy")
    return _canonical_field(
        operators.project(sqrt(G2_ADJOINT_TARGET_ENSTROPHY / direction_enstrophy) * projected)
    )


def construct_normalized_direction(
    operators: SpectralOperators,
    request: G2AdjointDirectionConstructionRequest,
) -> G2AdjointDirectionConstruction:
    if (
        request.source_tangent.shape != operators.velocity_shape
        or request.source_tangent.dtype.str != ARCHIVE_DTYPE.str
        or not request.source_tangent.flags.c_contiguous
    ):
        raise ValueError("Gate 8B direction source shape, dtype, or layout drifted")
    source = np.array(request.source_tangent, dtype=ARCHIVE_DTYPE, order="C", copy=True)
    if not np.isfinite(source).all():
        raise ValueError("Gate 8B direction source contains a nonfinite coefficient")
    source_coordinate = (
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.RAW_TANGENT,
            schedule_run_id=request.schedule_run_id,
            direction_id=request.direction_id,
            direction_role=request.direction_role,
        )
        if request.length_scale is None
        else G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.PROJECTED_TANGENT,
            schedule_run_id=request.schedule_run_id,
            length_scale=request.length_scale,
            direction_role=request.direction_role,
        )
    )
    source_structure = _archived_structure_field(
        _structure_id(request.source_member_name),
        source_coordinate,
        G2AdjointStructureArchiveRole.RESULTS,
        request.source_member_name,
        source,
    )
    if not structure_evidence(operators, source_structure).passed:
        raise ValueError("Gate 8B direction source is not an exact structural field")
    source_enstrophy = _direct_projected_enstrophy(operators, source)
    if not np.isfinite(source_enstrophy) or source_enstrophy <= 0.0:
        raise ValueError("Gate 8B normalized direction requires positive finite source enstrophy")
    scale = float(np.sqrt(np.float64(G2_ADJOINT_TARGET_ENSTROPHY / source_enstrophy)))
    if not np.isfinite(scale) or scale <= 0.0:
        raise ValueError("Gate 8B normalized direction scale is not positive and finite")
    direction = _canonical_field(operators.project(scale * source))
    if not np.isfinite(direction).all():
        raise ValueError("Gate 8B normalized direction contains a nonfinite coefficient")
    post_enstrophy = _direct_projected_enstrophy(operators, direction)
    if not np.isfinite(post_enstrophy) or post_enstrophy <= 0.0:
        raise ValueError("Gate 8B normalized direction has nonpositive post-enstrophy")
    source_link = G2AdjointFieldArchiveLink(
        member_name=request.source_member_name,
        byte_sha256=_field_digest(source),
    )
    direction_link = G2AdjointFieldArchiveLink(
        member_name=request.direction_member_name,
        byte_sha256=_field_digest(direction),
    )
    evidence = G2AdjointEvidenceFactory.normalized_direction(
        G2AdjointNormalizedDirectionPrimitives(
            schedule_run_id=request.schedule_run_id,
            length_scale=request.length_scale,
            direction_id=request.direction_id,
            direction_role=request.direction_role,
            source_tangent_archive_link=source_link,
            source_tangent_enstrophy=source_enstrophy,
            recomputed_source_tangent_enstrophy=_direct_projected_enstrophy(operators, source),
            normalization_scale=scale,
            normalized_direction_archive_link=direction_link,
            post_projection_enstrophy=post_enstrophy,
            recomputed_member_enstrophy=_direct_projected_enstrophy(operators, direction),
        )
    )
    return G2AdjointDirectionConstruction(direction=direction, evidence=evidence)


def h1_gradient_fields(
    operators: SpectralOperators,
    base: FourierVelocityField,
    l2_gradient: FourierVelocityField,
    length_scale: G2AdjointLengthScale,
) -> G2AdjointH1Fields:
    projected_base = operators.project(base)
    normal = terminal_enstrophy_covector(operators, projected_base)
    riesz_gradient = h1_riesz_inverse(operators, l2_gradient, length_scale)
    riesz_normal = h1_riesz_inverse(operators, normal, length_scale)
    denominator = operators.energy_inner_product(normal, riesz_normal)
    if not np.isfinite(denominator) or denominator <= 0.0:
        raise ValueError("Gate 8B H1 normal has a nonpositive metric norm")
    gamma = operators.energy_inner_product(normal, riesz_gradient) / denominator
    projected_gradient = _canonical_field(operators.project(riesz_gradient - gamma * riesz_normal))
    tangent = retraction_derivative(operators, projected_base, projected_gradient)
    return G2AdjointH1Fields(
        riesz_gradient=riesz_gradient,
        riesz_normal=riesz_normal,
        projected_gradient=projected_gradient,
        retraction_derivative=tangent,
    )


def h1_projected_gradient(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    base: FourierVelocityField,
    l2_gradient: FourierVelocityField,
    length_scale: G2AdjointLengthScale,
) -> G2AdjointGeometryFields:
    raw_fields = h1_gradient_fields(operators, base, l2_gradient, length_scale)
    riesz_gradient = raw_fields.riesz_gradient
    riesz_normal = raw_fields.riesz_normal
    projected_gradient = raw_fields.projected_gradient
    tangent = raw_fields.retraction_derivative
    suffix = _length_suffix(length_scale)
    role = (
        G2AdjointDirectionRole.RETRACTION_D_M_ELL0
        if length_scale == G2_ADJOINT_H1_LENGTHS[0]
        else G2AdjointDirectionRole.RETRACTION_D_M_ELL1
    )
    tangent_enstrophy = _direct_projected_enstrophy(operators, tangent)
    direction_id = f"{_member_token(schedule_run_id)}_d_m_{suffix}"
    availability = G2AdjointEvidenceFactory.projected_gradient_availability(
        G2AdjointProjectedGradientAvailabilityPrimitives(
            schedule_run_id=schedule_run_id,
            length_scale=length_scale,
            direction_role=role,
            projected_tangent_enstrophy=tangent_enstrophy,
            recomputed_projected_tangent_enstrophy=_direct_projected_enstrophy(
                operators,
                tangent,
            ),
            normalized_direction_id=(direction_id if tangent_enstrophy > 0.0 else None),
        )
    )
    fields = G2AdjointProjectedGradientFields(
        schedule_run_id=schedule_run_id,
        length_scale=length_scale,
        direction_role=role,
        riesz_gradient=G2AdjointFieldArchiveLink(
            member_name=f"{_member_token(schedule_run_id)}_g_h1_{suffix}_hat",
            byte_sha256=_field_digest(riesz_gradient),
        ),
        projected_gradient=G2AdjointFieldArchiveLink(
            member_name=f"{_member_token(schedule_run_id)}_g_m_{suffix}_hat",
            byte_sha256=_field_digest(projected_gradient),
        ),
        projected_tangent=G2AdjointFieldArchiveLink(
            member_name=f"{_member_token(schedule_run_id)}_w_m_{suffix}_hat",
            byte_sha256=_field_digest(tangent),
        ),
        projected_tangent_enstrophy=tangent_enstrophy,
        recomputed_projected_tangent_enstrophy=_direct_projected_enstrophy(
            operators,
            tangent,
        ),
    )
    normalized = None
    if isinstance(availability, G2AdjointAvailableProjectedGradient):
        normalized = construct_normalized_direction(
            operators,
            G2AdjointDirectionConstructionRequest(
                schedule_run_id=schedule_run_id,
                length_scale=length_scale,
                direction_id=direction_id,
                direction_role=role,
                source_member_name=fields.projected_tangent.member_name,
                direction_member_name=f"{_member_token(schedule_run_id)}_d_m_{suffix}_hat",
                source_tangent=tangent,
            ),
        )
    return G2AdjointGeometryFields(
        length_scale=length_scale,
        riesz_gradient=riesz_gradient,
        riesz_normal=riesz_normal,
        projected_gradient=projected_gradient,
        retraction_derivative=tangent,
        field_evidence=fields,
        availability=availability,
        normalized=normalized,
    )


def tangency_evidence(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    length_scale: G2AdjointLengthScale | None,
    normal: FourierVelocityField,
    direction: FourierVelocityField,
) -> G2AdjointTangencyEvidence:
    return G2AdjointEvidenceFactory.tangency(
        G2AdjointTangencyPrimitives(
            gate_id=(
                f"{schedule_run_id}:tangency:"
                f"{_length_suffix(length_scale) if length_scale is not None else 'd_raw'}"
            ),
            schedule_run_id=schedule_run_id,
            length_scale=length_scale,
            normal_pairing=operators.energy_inner_product(normal, direction),
            normal_norm=real_norm(operators, normal),
            direction_norm=real_norm(operators, direction),
        )
    )


def riesz_evidence(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    geometry: G2AdjointGeometryFields,
    l2_gradient: FourierVelocityField,
    direction: G2AdjointDirectionConstruction,
) -> G2AdjointRieszEvidence:
    metric_gradient = h1_apply(
        operators,
        geometry.projected_gradient,
        geometry.length_scale,
    )
    tangent = direction.direction
    return G2AdjointEvidenceFactory.riesz(
        G2AdjointRieszPrimitives(
            gate_id=(
                f"{schedule_run_id}:riesz:{_length_suffix(geometry.length_scale)}:"
                f"{direction.evidence.direction_role.value}"
            ),
            schedule_run_id=schedule_run_id,
            length_scale=geometry.length_scale,
            direction_id=direction.evidence.direction_id,
            direction_role=direction.evidence.direction_role,
            primitives=_pairing_primitives(
                operators,
                metric_gradient,
                tangent,
                l2_gradient,
                tangent,
            ),
        )
    )


def gradient_nonvacuity_evidence(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    geometry: G2AdjointGeometryFields,
) -> G2AdjointGradientNonvacuityEvidence:
    return G2AdjointEvidenceFactory.gradient_nonvacuity(
        G2AdjointGradientNonvacuityPrimitives(
            gate_id=(
                f"{schedule_run_id}:gradient_nonvacuity:{_length_suffix(geometry.length_scale)}"
            ),
            schedule_run_id=schedule_run_id,
            length_scale=geometry.length_scale,
            projected_gradient_norm=_h1_norm(
                operators,
                geometry.projected_gradient,
                geometry.length_scale,
            ),
            riesz_gradient_norm=_h1_norm(
                operators,
                geometry.riesz_gradient,
                geometry.length_scale,
            ),
        )
    )


def gram_evidence(
    operators: SpectralOperators,
    direction: FourierVelocityField,
    probe: G2AdjointProbeConstruction,
) -> G2AdjointGramEvidence:
    return G2AdjointEvidenceFactory.gram(
        G2AdjointGramPrimitives(
            gate_id="gram:connected_rank_three_probe",
            probe_id=probe.evidence.probe_id,
            probe_role=probe.evidence.probe_role,
            direction_pairing=operators.energy_inner_product(direction, probe.probe),
            first_norm=real_norm(operators, direction),
            second_norm=real_norm(operators, probe.probe),
        )
    )


def tangent_projection_identity(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    geometry: G2AdjointGeometryFields,
) -> G2AdjointFieldIdentityEvidence:
    return G2AdjointEvidenceFactory.field_identity(
        G2AdjointFieldIdentityPrimitives(
            gate_id=(
                f"{schedule_run_id}:tangent_projection:{_length_suffix(geometry.length_scale)}"
            ),
            kind=G2AdjointFieldIdentityKind.TANGENT_PROJECTION,
            schedule_run_id=schedule_run_id,
            length_scale=geometry.length_scale,
            error_norm=real_norm(
                operators,
                geometry.retraction_derivative - geometry.projected_gradient,
            ),
            left_norm=real_norm(operators, geometry.retraction_derivative),
            right_norm=real_norm(operators, geometry.projected_gradient),
        )
    )


def retraction_evidence(
    operators: SpectralOperators,
    schedule_run_id: G2AdjointRunId,
    base: FourierVelocityField,
    direction: G2AdjointDirectionConstruction,
) -> G2AdjointRetractionEvidence:
    identity = direction.evidence
    analytic = retraction_derivative(operators, base, direction.direction)
    analytic_evidence = G2AdjointEvidenceFactory.field_identity(
        G2AdjointFieldIdentityPrimitives(
            gate_id=f"{schedule_run_id}:retraction_derivative:{identity.direction_role.value}",
            kind=G2AdjointFieldIdentityKind.RETRACTION_DERIVATIVE,
            schedule_run_id=schedule_run_id,
            length_scale=identity.length_scale,
            error_norm=real_norm(operators, analytic - direction.direction),
            left_norm=real_norm(operators, analytic),
            right_norm=real_norm(operators, direction.direction),
        )
    )
    endpoints: list[G2AdjointRetractionEndpointEvidence] = []
    centered: list[G2AdjointRetractionDerivativeSample] = []
    for epsilon in G2_ADJOINT_EPSILONS:
        minus = retract_to_enstrophy(operators, base, -epsilon * direction.direction)
        plus = retract_to_enstrophy(operators, base, epsilon * direction.direction)
        endpoint_enstrophies = (
            _direct_projected_enstrophy(operators, minus),
            _direct_projected_enstrophy(operators, plus),
        )
        padding_scale = max(*endpoint_enstrophies, G2_ADJOINT_TARGET_ENSTROPHY, 1.0e-30)
        signed_endpoints: tuple[
            tuple[Literal["minus"], Enstrophy],
            tuple[Literal["plus"], Enstrophy],
        ] = (("minus", endpoint_enstrophies[0]), ("plus", endpoint_enstrophies[1]))
        endpoints.extend(
            G2AdjointEvidenceFactory.retraction_endpoint(
                G2AdjointRetractionEndpointPrimitives(
                    gate_id=(
                        f"{schedule_run_id}:retraction_endpoint:"
                        f"{identity.direction_role.value}:{epsilon:.17g}:{sign}"
                    ),
                    epsilon=epsilon,
                    sign=sign,
                    terminal_enstrophy=value,
                    target_enstrophy=G2_ADJOINT_TARGET_ENSTROPHY,
                    padding_scale=padding_scale,
                )
            )
            for sign, value in signed_endpoints
        )
        centered_field = _canonical_field((plus - minus) / (2.0 * epsilon))
        centered.append(
            G2AdjointEvidenceFactory.retraction_derivative(
                G2AdjointRetractionDerivativePrimitives(
                    gate_id=(
                        f"{schedule_run_id}:retraction_centered:"
                        f"{identity.direction_role.value}:{epsilon:.17g}"
                    ),
                    epsilon=epsilon,
                    error_norm=real_norm(operators, centered_field - analytic),
                    centered_norm=real_norm(operators, centered_field),
                    target_norm=real_norm(operators, analytic),
                )
            )
        )
    return G2AdjointEvidenceFactory.retraction(
        G2AdjointRetractionPrimitives(
            gate_id=f"{schedule_run_id}:retraction:{identity.direction_role.value}",
            schedule_run_id=schedule_run_id,
            direction_id=identity.direction_id,
            direction_role=identity.direction_role,
            length_scale=identity.length_scale,
            analytic_derivative=analytic_evidence,
            endpoints=tuple(endpoints),
            centered_derivatives=tuple(centered),
        )
    )


def _sparse_shear(
    operators: SpectralOperators,
    phase: Literal["sine", "cosine"],
) -> FourierVelocityField:
    field = np.zeros(operators.velocity_shape, dtype=ARCHIVE_DTYPE, order="C")
    positive = -0.5j if phase == "sine" else 0.5
    negative = np.conjugate(positive)
    field[0, 0, 1, 0] = positive
    field[0, 0, -1, 0] = negative
    return _canonical_field(field)


def sparse_shear_coefficient_evidence(
    field: FourierVelocityField,
    fixture_id: G2AdjointFixtureId,
    phase: Literal["sine", "cosine"],
) -> G2AdjointCategoricalCoefficientEvidence:
    positive = -0.5j if phase == "sine" else 0.5
    analytic = np.ascontiguousarray(
        np.asarray((positive, np.conjugate(positive)), dtype=ARCHIVE_DTYPE)
    )
    recorded = np.ascontiguousarray(field[0, 0, (1, -1), 0], dtype=ARCHIVE_DTYPE)
    outside_support = field.copy()
    outside_support[0, 0, 1, 0] = 0.0
    outside_support[0, 0, -1, 0] = 0.0
    return G2AdjointEvidenceFactory.categorical_coefficient(
        G2AdjointCategoricalCoefficientPrimitives(
            gate_id=f"categorical:{fixture_id}",
            fixture_id=fixture_id,
            recorded_coefficient_bytes_sha256=sha256(recorded.tobytes(order="C")).hexdigest(),
            analytic_coefficient_bytes_sha256=sha256(analytic.tobytes(order="C")).hexdigest(),
            outside_support_positive_zero=_is_bitwise_positive_zero(outside_support),
        )
    )


def build_connected_rank_three_probe(
    config: G2AdjointConfig,
) -> G2AdjointProbeConstruction:
    operators = SpectralOperators(config.integrations[-1])
    raw = normalized_mode_network_hat(
        minimal_connected_rank_three_family(
            config.integrations[-1],
            config.probe_parameters,
        )
    )
    raw_projected = _canonical_field(operators.project(raw))
    raw_enstrophy = _direct_projected_enstrophy(operators, raw_projected)
    if not np.isfinite(raw_enstrophy) or raw_enstrophy <= 0.0:
        raise ValueError("Gate 8B connected probe has nonpositive raw enstrophy")
    scale = float(np.sqrt(np.float64(G2_ADJOINT_TARGET_ENSTROPHY / raw_enstrophy)))
    probe = _canonical_field(operators.project(scale * raw_projected))
    post_enstrophy = _direct_projected_enstrophy(operators, probe)
    evidence = G2AdjointEvidenceFactory.probe(
        G2AdjointProbePrimitives(
            probe_id=G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID,
            probe_role=G2AdjointProbeRole.CONNECTED_RANK_THREE,
            fixture_member_name="connected_rank_three_probe_hat",
            byte_sha256=_field_digest(probe),
            raw_projected_enstrophy=raw_enstrophy,
            recomputed_raw_projected_enstrophy=_direct_projected_enstrophy(
                operators,
                raw_projected,
            ),
            normalization_scale=scale,
            post_projection_enstrophy=post_enstrophy,
            recomputed_member_enstrophy=_direct_projected_enstrophy(operators, probe),
        )
    )
    return G2AdjointProbeConstruction(
        raw_projected=raw_projected,
        probe=probe,
        evidence=evidence,
    )


def build_g2_adjoint_fixture_members(
    config: G2AdjointConfig,
) -> tuple[G2Gate8AFieldMembers, G2AdjointFieldMembers]:
    gate8a_config = frozen_g2_gradient_oracle_config()
    gate8a_fixtures = build_g2_fixture_members(gate8a_config)
    operators = SpectralOperators(config.integrations[-1])
    probe = build_connected_rank_three_probe(config).probe
    gate8a_archive_members = tuple(
        (name, G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD, field)
        for name, field in gate8a_fixtures
    )
    fixtures: G2AdjointFieldMembers = (
        *gate8a_archive_members,
        (
            "connected_rank_three_probe_hat",
            G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD,
            probe,
        ),
        (
            "sparse_sine_shear_hat",
            G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD,
            _sparse_shear(operators, "sine"),
        ),
        (
            "sparse_cosine_shear_hat",
            G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD,
            _sparse_shear(operators, "cosine"),
        ),
    )
    return gate8a_fixtures, fixtures


def load_and_verify_gate8a_fixture_dependency(
    repository_root: EvidenceDirectory,
) -> tuple[G2AdjointGate8AFixtureArchiveEvidence, G2Gate8AFieldMembers]:
    report_path = repository_root / G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS[5][0]
    report = G2GradientOracleReport.model_validate_json(report_path.read_bytes(), strict=True)
    retained_archive = report.payload.archives[0]
    if not isinstance(retained_archive, G2ArchiveEvidence) or retained_archive.role != "fixtures":
        raise RuntimeError("Gate 8B retained Gate 8A report lacks its fixture archive")
    archive_path = repository_root / retained_archive.path
    retained_members = read_and_verify_g2_archive(retained_archive, archive_path)
    expected_members = build_g2_fixture_members(frozen_g2_gradient_oracle_config())
    if tuple(name for name, _ in retained_members) != tuple(name for name, _ in expected_members):
        raise RuntimeError("Gate 8B regenerated Gate 8A fixture member order drifted")
    if any(
        retained.shape != expected.shape
        or retained.dtype != expected.dtype
        or not retained.flags.c_contiguous
        or retained.tobytes(order="C") != expected.tobytes(order="C")
        for (_, retained), (_, expected) in zip(retained_members, expected_members, strict=True)
    ):
        raise RuntimeError("Gate 8B regenerated Gate 8A fixture coefficient bytes drifted")
    members = (
        _gate8a_dependency_member(retained_archive.members[0]),
        _gate8a_dependency_member(retained_archive.members[1]),
        _gate8a_dependency_member(retained_archive.members[2]),
        _gate8a_dependency_member(retained_archive.members[3]),
    )
    evidence = G2AdjointGate8AFixtureArchiveEvidence(
        role="gate8a_fixtures",
        path=retained_archive.path,
        archive_format="npz-stored-deterministic",
        sha256=retained_archive.sha256,
        members=members,
    )
    return evidence, retained_members


def _gate8a_dependency_member(
    member: G2ArchiveMember,
) -> G2AdjointGate8AFixtureArchiveMember:
    payload = member.model_dump()
    payload["contiguity"] = "C"
    return G2AdjointGate8AFixtureArchiveMember.model_validate(payload, strict=True)


def integrate_forward_trajectory(
    integration: G2AdjointIntegrationConfig,
    initial: FourierVelocityField,
    direction: FourierVelocityField,
) -> G2AdjointForwardTrajectory:
    integrator = FixedStepIntegratingFactorRK4(integration)
    states = [_canonical_field(integrator.operators.project(initial))]
    tangents = [_canonical_field(integrator.operators.project(direction))]
    for _ in range(integration.step_count):
        (state, tangent), _ = integrator.step_with_tangent(states[-1], tangents[-1])
        states.append(_canonical_field(state))
        tangents.append(_canonical_field(tangent))
    return G2AdjointForwardTrajectory(states=tuple(states), tangents=tuple(tangents))


def _trajectory_anchor(
    kind: G2AdjointTrajectoryEndpointKind,
    member_name: G2AdjointArchiveMemberName,
    field: FourierVelocityField,
    probe: GatePassedFlag,
) -> G2AdjointTrajectoryEndpointAnchor:
    return G2AdjointTrajectoryEndpointAnchor(
        kind=kind,
        member_name=member_name,
        byte_sha256=_field_digest(field),
        probe_id=(G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID if probe else None),
        probe_role=(G2AdjointProbeRole.CONNECTED_RANK_THREE if probe else None),
    )


def reverse_trajectory(
    integration: G2AdjointIntegrationConfig,
    forward: G2AdjointForwardTrajectory,
    terminal_covector: FourierVelocityField,
    kind: G2AdjointPairingKind,
    member_prefix: NonblankText,
) -> G2AdjointReverseTrajectory:
    if kind not in {
        G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
    }:
        raise ValueError("Gate 8B reverse trajectory requires a terminal pairing kind")
    integrator = FixedStepIntegratingFactorRK4(integration)
    covectors = [_canonical_field(integrator.operators.project(terminal_covector))]
    recomputed_terminals: list[FourierVelocityField] = []
    reverse_steps = []
    for step_index in range(integration.step_count - 1, -1, -1):
        incoming = covectors[-1]
        (recomputed_terminal, initial_covector), _ = integrator.step_with_adjoint(
            forward.states[step_index],
            incoming,
        )
        if not np.array_equal(recomputed_terminal, forward.states[step_index + 1]):
            raise RuntimeError("Gate 8B accepted-state reverse replay changed coefficient bytes")
        recomputed_terminals.append(_canonical_field(recomputed_terminal))
        covectors.append(_canonical_field(initial_covector))
        reverse_steps.append(
            G2AdjointReverseStepDigest(
                step_index=step_index,
                recomputed_terminal_sha256=_field_digest(recomputed_terminal),
                incoming_covector_sha256=_field_digest(incoming),
                initial_covector_sha256=_field_digest(initial_covector),
            )
        )
    ordered_covectors = tuple(reversed(covectors))
    accepted_digests = tuple(
        G2AdjointAcceptedStateDigest(step_index=index, state_sha256=_field_digest(state))
        for index, state in enumerate(forward.states)
    )
    terminal_kind = (
        G2AdjointTrajectoryEndpointKind.TERMINAL_ARBITRARY_PROBE
        if kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE
        else G2AdjointTrajectoryEndpointKind.TERMINAL_K_U_M
    )
    archive_prefix = _member_token(member_prefix)
    digest = G2AdjointTrajectoryDigest(
        schedule_run_id=integration.run_id,
        covector_kind=kind,
        accepted_states=accepted_digests,
        reverse_steps=tuple(reverse_steps),
        initial_state_anchor=_trajectory_anchor(
            G2AdjointTrajectoryEndpointKind.INITIAL_GATE8A_STATE,
            "nonlinear_initial_hat",
            forward.states[0],
            False,
        ),
        terminal_state_anchor=_trajectory_anchor(
            G2AdjointTrajectoryEndpointKind.TERMINAL_STATE,
            f"{_member_token(integration.run_id)}_terminal_state_hat",
            forward.states[-1],
            False,
        ),
        terminal_covector_anchor=_trajectory_anchor(
            terminal_kind,
            f"{archive_prefix}_terminal_covector_hat",
            ordered_covectors[-1],
            kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
        ),
        initial_covector_anchor=_trajectory_anchor(
            G2AdjointTrajectoryEndpointKind.INITIAL_COVECTOR,
            f"{archive_prefix}_initial_covector_hat",
            ordered_covectors[0],
            False,
        ),
    )
    return G2AdjointReverseTrajectory(
        covectors=ordered_covectors,
        recomputed_terminals=tuple(recomputed_terminals),
        digest=digest,
    )


def unit_shear_control(
    integration: G2AdjointIntegrationConfig,
    shear: FourierVelocityField,
) -> G2AdjointUnitShearControl:
    forward = integrate_forward_trajectory(integration, shear, shear)
    integrator = FixedStepIntegratingFactorRK4(integration)
    operators = integrator.operators
    terminal = terminal_enstrophy_covector(operators, forward.states[-1])
    reverse = reverse_trajectory(
        integration,
        forward,
        terminal,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        f"{integration.run_id}_unit_shear",
    )
    exact_gradient = _canonical_field(
        operators.project(
            operators.wave_number_squared
            * np.exp(
                -2.0
                * integration.viscosity
                * operators.wave_number_squared
                * integration.final_time
            )
            * operators.project(shear)
        )
    )
    actual_gradient = reverse.covectors[0]
    identity = G2AdjointEvidenceFactory.field_identity(
        G2AdjointFieldIdentityPrimitives(
            gate_id=f"{integration.run_id}:unit_shear_adjoint",
            kind=G2AdjointFieldIdentityKind.UNIT_SHEAR_ADJOINT,
            schedule_run_id=integration.run_id,
            length_scale=None,
            error_norm=real_norm(operators, actual_gradient - exact_gradient),
            left_norm=real_norm(operators, actual_gradient),
            right_norm=real_norm(operators, exact_gradient),
        )
    )
    exact_target = G2AdjointEvidenceFactory.exact_target(
        G2AdjointExactTargetPrimitives(
            gate_id=f"{integration.run_id}:unit_shear_target",
            kind=G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT,
            fixture_id="unit_shear",
            schedule_run_id=integration.run_id,
            length_scale=None,
            mode_squared_radius=None,
            recorded_value=operators.energy_inner_product(actual_gradient, shear),
        )
    )
    return G2AdjointUnitShearControl(
        forward=forward,
        reverse=reverse,
        field_identity=identity,
        exact_target=exact_target,
    )


def _h1_norm(
    operators: SpectralOperators,
    field: FourierVelocityField,
    length_scale: G2AdjointLengthScale,
) -> float:
    pairing = operators.energy_inner_product(
        h1_apply(operators, field, length_scale),
        field,
    )
    return sqrt(max(pairing, 0.0))


def shear_controls(
    integration: G2AdjointIntegrationConfig,
    unit: G2AdjointUnitShearControl,
    archived_shear: FourierVelocityField,
    sparse_sine: FourierVelocityField,
    sparse_cosine: FourierVelocityField,
) -> G2AdjointShearControls:
    operators = FixedStepIntegratingFactorRK4(integration).operators
    shear_gradient = unit.reverse.covectors[0]
    quadrature = G2AdjointEvidenceFactory.analytic_zero(
        G2AdjointAnalyticZeroPrimitives(
            gate_id=f"{integration.run_id}:zero:quadrature",
            kind=G2AdjointAnalyticZeroKind.QUADRATURE_DERIVATIVE,
            schedule_run_id=integration.run_id,
            length_scale=None,
            numerator=abs(operators.energy_inner_product(shear_gradient, sparse_cosine)),
            denominator_left_norm=real_norm(operators, shear_gradient),
            denominator_right_norm=real_norm(operators, sparse_cosine),
        )
    )
    constrained = tuple(
        h1_gradient_fields(
            operators,
            archived_shear,
            shear_gradient,
            length_scale,
        )
        for length_scale in G2_ADJOINT_H1_LENGTHS
    )
    constrained_zeros = tuple(
        G2AdjointEvidenceFactory.analytic_zero(
            G2AdjointAnalyticZeroPrimitives(
                gate_id=f"{integration.run_id}:zero:constrained:{_length_suffix(length_scale)}",
                kind=G2AdjointAnalyticZeroKind.CONSTRAINED_GRADIENT,
                schedule_run_id=integration.run_id,
                length_scale=length_scale,
                numerator=_h1_norm(operators, fields.projected_gradient, length_scale),
                denominator_left_norm=_h1_norm(
                    operators,
                    fields.riesz_gradient,
                    length_scale,
                ),
                denominator_right_norm=None,
            )
        )
        for length_scale, fields in zip(G2_ADJOINT_H1_LENGTHS, constrained, strict=True)
    )
    radial = retraction_derivative(operators, archived_shear, archived_shear)
    radial_zero = G2AdjointEvidenceFactory.analytic_zero(
        G2AdjointAnalyticZeroPrimitives(
            gate_id=f"{integration.run_id}:zero:radial_retraction",
            kind=G2AdjointAnalyticZeroKind.RADIAL_RETRACTION_DERIVATIVE,
            schedule_run_id=integration.run_id,
            length_scale=None,
            numerator=real_norm(operators, radial),
            denominator_left_norm=real_norm(operators, archived_shear),
            denominator_right_norm=None,
        )
    )
    sparse_targets = tuple(
        G2AdjointEvidenceFactory.exact_target(
            G2AdjointExactTargetPrimitives(
                gate_id=f"{integration.run_id}:target:{fixture_id}",
                kind=G2AdjointExactTargetKind.SPARSE_SHEAR_ENSTROPHY,
                fixture_id=fixture_id,
                schedule_run_id=integration.run_id,
                length_scale=None,
                mode_squared_radius=None,
                recorded_value=_direct_projected_enstrophy(operators, field),
            )
        )
        for fixture_id, field in (
            ("sparse_sine_shear", sparse_sine),
            ("sparse_cosine_shear", sparse_cosine),
        )
    )
    multiplier_targets = tuple(
        G2AdjointEvidenceFactory.exact_target(
            G2AdjointExactTargetPrimitives(
                gate_id=(
                    f"{integration.run_id}:target:h1_multiplier:{_length_suffix(length_scale)}"
                ),
                kind=G2AdjointExactTargetKind.H1_MULTIPLIER,
                fixture_id="h1_multiplier",
                schedule_run_id=integration.run_id,
                length_scale=length_scale,
                mode_squared_radius=1,
                recorded_value=float(
                    1.0 + length_scale**2 * operators.wave_number_squared[0, 1, 0]
                ),
            )
        )
        for length_scale in G2_ADJOINT_H1_LENGTHS
    )
    return G2AdjointShearControls(
        unit=unit,
        analytic_zeros=(quadrature, constrained_zeros[0], constrained_zeros[1], radial_zero),
        exact_targets=(
            unit.exact_target,
            sparse_targets[0],
            sparse_targets[1],
            multiplier_targets[0],
            multiplier_targets[1],
        ),
    )


def _projection_contamination(operators: SpectralOperators) -> FourierVelocityField:
    contamination = np.zeros(operators.velocity_shape, dtype=ARCHIVE_DTYPE, order="C")
    contamination[:, 0, 0, 0] = (0.25, -0.5, 0.75)
    contamination[0, 1, 0, 0] = 0.125
    contamination[0, -1, 0, 0] = 0.125
    contamination[1, 11, 0, 0] = 0.2 + 0.1j
    contamination[1, -11, 0, 0] = 0.2 - 0.1j
    return _canonical_field(contamination)


def _schedule_result_members(
    schedule: G2AdjointScheduleNumerics,
) -> G2AdjointFieldMembers:
    run_id = _member_token(schedule.integration.run_id)
    physical = G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
    members: list[G2AdjointFieldMember] = [
        (f"{run_id}_terminal_state_hat", physical, schedule.forward.states[-1]),
        (f"{run_id}_terminal_tangent_hat", physical, schedule.forward.tangents[-1]),
        (
            f"{run_id}_arbitrary_initial_covector_hat",
            physical,
            schedule.arbitrary_reverse.covectors[0],
        ),
        (
            f"{run_id}_arbitrary_terminal_covector_hat",
            physical,
            schedule.arbitrary_reverse.covectors[-1],
        ),
        (
            f"{run_id}_objective_initial_covector_hat",
            physical,
            schedule.objective_reverse.covectors[0],
        ),
        (
            f"{run_id}_objective_terminal_covector_hat",
            physical,
            schedule.objective_reverse.covectors[-1],
        ),
        (
            f"{run_id}_shear_terminal_state_hat",
            physical,
            schedule.unit_shear.forward.states[-1],
        ),
        (
            f"{run_id}_shear_terminal_tangent_hat",
            physical,
            schedule.unit_shear.forward.tangents[-1],
        ),
        (
            f"{run_id}_shear_initial_covector_hat",
            physical,
            schedule.unit_shear.reverse.covectors[0],
        ),
        (
            f"{run_id}_shear_terminal_covector_hat",
            physical,
            schedule.unit_shear.reverse.covectors[-1],
        ),
    ]
    members.append((f"{run_id}_t_raw_hat", physical, schedule.raw_retraction_tangent))
    members.append((f"{run_id}_d_raw_hat", physical, schedule.raw_direction.direction))
    for geometry in schedule.geometries:
        suffix = _length_suffix(geometry.length_scale)
        geometry_fields = (
            ("g_h1", geometry.riesz_gradient),
            ("n_h1", geometry.riesz_normal),
            ("g_m", geometry.projected_gradient),
            ("w_m", geometry.retraction_derivative),
        )
        members.extend(
            (f"{run_id}_{name}_{suffix}_hat", physical, field) for name, field in geometry_fields
        )
        if geometry.normalized is not None:
            members.append(
                (
                    f"{run_id}_d_m_{suffix}_hat",
                    physical,
                    geometry.normalized.direction,
                )
            )
    direction_fields = (
        ("d_raw", schedule.raw_direction.direction),
        *(
            (
                f"d_m_{_length_suffix(geometry.length_scale)}",
                geometry.normalized.direction,
            )
            for geometry in schedule.geometries
            if geometry.normalized is not None
        ),
    )
    operators = FixedStepIntegratingFactorRK4(schedule.integration).operators
    for direction_name, direction in direction_fields:
        for epsilon in G2_ADJOINT_EPSILONS:
            members.append(
                (
                    f"{run_id}_{direction_name}_retraction_minus_"
                    f"{_member_token(f'{epsilon:.17g}')}_hat",
                    physical,
                    retract_to_enstrophy(
                        operators,
                        schedule.forward.states[0],
                        -epsilon * direction,
                    ),
                )
            )
            members.append(
                (
                    f"{run_id}_{direction_name}_retraction_plus_"
                    f"{_member_token(f'{epsilon:.17g}')}_hat",
                    physical,
                    retract_to_enstrophy(
                        operators,
                        schedule.forward.states[0],
                        epsilon * direction,
                    ),
                )
            )
    return tuple(members)


def _structure_id(field_name: G2AdjointStructureFieldName) -> G2AdjointStructureId:
    return f"structure:{field_name.removesuffix('_hat')}"


def _fixture_structure_fields(
    fixture_members: G2AdjointFieldMembers,
) -> G2AdjointStructureFields:
    structures: list[G2AdjointStructureField] = []
    for member_name, disposition, field in fixture_members:
        if disposition is G2AdjointArchiveMemberDisposition.RAW_CONTAMINATION:
            continue
        if member_name in {
            "nonlinear_direction_hat",
            "nonlinear_initial_hat",
            "shear_direction_hat",
            "shear_initial_hat",
        }:
            coordinate = G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.GATE8A_PHYSICAL_FIXTURE,
                fixture_id=member_name,
            )
        elif member_name == "connected_rank_three_probe_hat":
            coordinate = G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.CONNECTED_RANK_THREE_PROBE,
                fixture_id=G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID,
            )
        else:
            coordinate = G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.SPARSE_SHEAR_FIXTURE,
                fixture_id=member_name.removesuffix("_hat"),
            )
        structures.append(
            _archived_structure_field(
                _structure_id(member_name),
                coordinate,
                G2AdjointStructureArchiveRole.FIXTURES,
                member_name,
                field,
            )
        )
    if len(structures) != 7:
        raise RuntimeError("Gate 8B global structural enumeration drifted")
    return tuple(structures)


def _schedule_structure_fields(
    schedule: G2AdjointScheduleNumerics,
    retained_members: G2AdjointFieldMembers,
) -> G2AdjointStructureFields:
    run_id = _member_token(schedule.integration.run_id)
    retained_by_name = {name: item for item in retained_members for name in (item[0],)}
    structures: list[G2AdjointStructureField] = []

    def append_structure(
        name: G2AdjointStructureFieldName,
        coordinate: G2AdjointStructureCoordinate,
        field: FourierVelocityField,
        archived: GatePassedFlag,
    ) -> None:
        if archived:
            retained = retained_by_name.get(name)
            if (
                retained is None
                or retained[1] is not G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
                or retained[2].tobytes(order="C") != field.tobytes(order="C")
            ):
                raise RuntimeError("Gate 8B retained structural field bytes drifted")
            structures.append(
                _archived_structure_field(
                    _structure_id(name),
                    coordinate,
                    G2AdjointStructureArchiveRole.RESULTS,
                    retained[0],
                    retained[2],
                )
            )
            return
        structures.append(_regenerated_structure_field(_structure_id(name), coordinate, field))

    final_index = schedule.integration.step_count
    for index, field in enumerate(schedule.forward.states):
        name = (
            f"{run_id}_terminal_state_hat"
            if index == final_index
            else f"{run_id}_state_{index:03d}_hat"
        )
        append_structure(
            name,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.FORWARD_STATE,
                schedule_run_id=schedule.integration.run_id,
                step_index=index,
            ),
            field,
            index == final_index,
        )
    for index, field in enumerate(schedule.forward.tangents):
        name = (
            f"{run_id}_terminal_tangent_hat"
            if index == final_index
            else f"{run_id}_tangent_{index:03d}_hat"
        )
        append_structure(
            name,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.FORWARD_TANGENT,
                schedule_run_id=schedule.integration.run_id,
                step_index=index,
            ),
            field,
            index == final_index,
        )
    reverse_families = (
        (
            "arbitrary",
            G2AdjointStructureRole.ARBITRARY_REVERSE_COVECTOR,
            G2AdjointStructureRole.ARBITRARY_RECOMPUTED_TERMINAL,
            schedule.arbitrary_reverse,
        ),
        (
            "objective",
            G2AdjointStructureRole.OBJECTIVE_REVERSE_COVECTOR,
            G2AdjointStructureRole.OBJECTIVE_RECOMPUTED_TERMINAL,
            schedule.objective_reverse,
        ),
    )
    for family_name, covector_role, terminal_role, reverse in reverse_families:
        for index, field in enumerate(reverse.covectors):
            if index == 0:
                name = f"{run_id}_{family_name}_initial_covector_hat"
            elif index == final_index:
                name = f"{run_id}_{family_name}_terminal_covector_hat"
            else:
                name = f"{run_id}_{family_name}_covector_{index:03d}_hat"
            append_structure(
                name,
                G2AdjointStructureCoordinate(
                    role=covector_role,
                    schedule_run_id=schedule.integration.run_id,
                    step_index=index,
                ),
                field,
                index in {0, final_index},
            )
        for step_index, field in zip(
            range(final_index - 1, -1, -1),
            reverse.recomputed_terminals,
            strict=True,
        ):
            name = f"{run_id}_{family_name}_recomputed_terminal_{step_index:03d}_hat"
            append_structure(
                name,
                G2AdjointStructureCoordinate(
                    role=terminal_role,
                    schedule_run_id=schedule.integration.run_id,
                    step_index=step_index,
                ),
                field,
                False,
            )
    for local in schedule.local_step_fields:
        tangent_name = f"{run_id}_one_step_tangent_terminal_{local.step_index:03d}_hat"
        append_structure(
            tangent_name,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.LOCAL_ONE_STEP_TANGENT_TERMINAL,
                schedule_run_id=schedule.integration.run_id,
                step_index=local.step_index,
            ),
            local.tangent_terminal,
            False,
        )
        covector_name = f"{run_id}_one_step_initial_covector_{local.step_index:03d}_hat"
        append_structure(
            covector_name,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.LOCAL_ONE_STEP_INITIAL_COVECTOR,
                schedule_run_id=schedule.integration.run_id,
                step_index=local.step_index,
            ),
            local.initial_covector,
            False,
        )
    shear = schedule.unit_shear
    for family_name, role, fields in (
        ("state", G2AdjointStructureRole.SHEAR_FORWARD_STATE, shear.forward.states),
        ("tangent", G2AdjointStructureRole.SHEAR_FORWARD_TANGENT, shear.forward.tangents),
        ("covector", G2AdjointStructureRole.SHEAR_REVERSE_COVECTOR, shear.reverse.covectors),
    ):
        for index, field in enumerate(fields):
            if family_name == "covector" and index == 0:
                name = f"{run_id}_shear_initial_covector_hat"
            elif index == final_index:
                name = f"{run_id}_shear_terminal_{family_name}_hat"
            else:
                name = f"{run_id}_shear_{family_name}_{index:03d}_hat"
            append_structure(
                name,
                G2AdjointStructureCoordinate(
                    role=role,
                    schedule_run_id=schedule.integration.run_id,
                    step_index=index,
                ),
                field,
                index == final_index or (family_name == "covector" and index == 0),
            )
    for step_index, field in zip(
        range(final_index - 1, -1, -1),
        shear.reverse.recomputed_terminals,
        strict=True,
    ):
        name = f"{run_id}_shear_recomputed_terminal_{step_index:03d}_hat"
        append_structure(
            name,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.SHEAR_RECOMPUTED_TERMINAL,
                schedule_run_id=schedule.integration.run_id,
                step_index=step_index,
            ),
            field,
            False,
        )
    raw_direction = schedule.raw_direction.evidence
    append_structure(
        f"{run_id}_t_raw_hat",
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.RAW_TANGENT,
            schedule_run_id=schedule.integration.run_id,
            direction_id=raw_direction.direction_id,
            direction_role=raw_direction.direction_role,
        ),
        schedule.raw_retraction_tangent,
        True,
    )
    append_structure(
        f"{run_id}_d_raw_hat",
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
            schedule_run_id=schedule.integration.run_id,
            direction_id=raw_direction.direction_id,
            direction_role=raw_direction.direction_role,
        ),
        schedule.raw_direction.direction,
        True,
    )
    for geometry in schedule.geometries:
        suffix = _length_suffix(geometry.length_scale)
        direction_role = (
            G2AdjointDirectionRole.RETRACTION_D_M_ELL0
            if geometry.length_scale == G2_ADJOINT_H1_LENGTHS[0]
            else G2AdjointDirectionRole.RETRACTION_D_M_ELL1
        )
        geometry_fields = (
            (G2AdjointStructureRole.RIESZ_GRADIENT, "g_h1", geometry.riesz_gradient),
            (G2AdjointStructureRole.RIESZ_NORMAL, "n_h1", geometry.riesz_normal),
            (
                G2AdjointStructureRole.PROJECTED_GRADIENT,
                "g_m",
                geometry.projected_gradient,
            ),
            (
                G2AdjointStructureRole.PROJECTED_TANGENT,
                "w_m",
                geometry.retraction_derivative,
            ),
        )
        for role, field_name, field in geometry_fields:
            name = f"{run_id}_{field_name}_{suffix}_hat"
            append_structure(
                name,
                G2AdjointStructureCoordinate(
                    role=role,
                    schedule_run_id=schedule.integration.run_id,
                    length_scale=geometry.length_scale,
                    direction_role=direction_role,
                ),
                field,
                True,
            )
        if geometry.normalized is not None:
            normalized = geometry.normalized
            name = f"{run_id}_d_m_{suffix}_hat"
            append_structure(
                name,
                G2AdjointStructureCoordinate(
                    role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
                    schedule_run_id=schedule.integration.run_id,
                    length_scale=geometry.length_scale,
                    direction_id=normalized.evidence.direction_id,
                    direction_role=normalized.evidence.direction_role,
                ),
                normalized.direction,
                True,
            )
    directions = (
        schedule.raw_direction,
        *(geometry.normalized for geometry in schedule.geometries if geometry.normalized),
    )
    for direction in directions:
        identity = direction.evidence
        direction_name = (
            "d_raw"
            if identity.length_scale is None
            else f"d_m_{_length_suffix(identity.length_scale)}"
        )
        for epsilon in G2_ADJOINT_EPSILONS:
            for sign in ("minus", "plus"):
                name = (
                    f"{run_id}_{direction_name}_retraction_{sign}_"
                    f"{_member_token(f'{epsilon:.17g}')}_hat"
                )
                retained_field = retained_by_name[name][2]
                append_structure(
                    name,
                    G2AdjointStructureCoordinate(
                        role=G2AdjointStructureRole.RETRACTION_ENDPOINT,
                        schedule_run_id=schedule.integration.run_id,
                        length_scale=identity.length_scale,
                        direction_id=identity.direction_id,
                        direction_role=identity.direction_role,
                        epsilon=epsilon,
                        sign=sign,
                    ),
                    retained_field,
                    True,
                )
    expected_count = (
        10 * final_index
        + 31
        + 11 * sum(geometry.normalized is not None for geometry in schedule.geometries)
    )
    structure_ids = tuple(item.structure_id for item in structures)
    if len(structures) != expected_count or len(set(structure_ids)) != len(structures):
        raise RuntimeError("Gate 8B schedule structural enumeration drifted")
    archived_names = tuple(
        item.retention.member_name
        for item in structures
        if isinstance(item.retention, G2AdjointArchivedStructureRetention)
    )
    if archived_names != tuple(item[0] for item in retained_members):
        raise RuntimeError("Gate 8B archived structural subset order drifted")
    return tuple(structures)


def _length_suffix(length_scale: G2AdjointLengthScale) -> NonblankText:
    return "ell0" if length_scale == G2_ADJOINT_H1_LENGTHS[0] else "ell1"


def _member_token(value: NonblankText) -> NonblankText:
    return value.replace("-", "_").replace(".", "p").replace("+", "p")


def build_g2_adjoint_schedule_numerics(
    integration: G2AdjointIntegrationConfig,
    initial: FourierVelocityField,
    direction: FourierVelocityField,
    probe: FourierVelocityField,
    shear: FourierVelocityField,
) -> G2AdjointScheduleNumerics:
    started = perf_counter()
    forward = integrate_forward_trajectory(integration, initial, direction)
    arbitrary = reverse_trajectory(
        integration,
        forward,
        probe,
        G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
        f"{integration.run_id}_arbitrary",
    )
    integrator = FixedStepIntegratingFactorRK4(integration)
    operators = integrator.operators
    objective_terminal = terminal_enstrophy_covector(operators, forward.states[-1])
    objective = reverse_trajectory(
        integration,
        forward,
        objective_terminal,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        f"{integration.run_id}_objective",
    )
    local_step_fields = tuple(
        G2AdjointLocalStepFields(
            step_index=step_index,
            tangent_terminal=_canonical_field(
                integrator.step_with_tangent(
                    forward.states[step_index],
                    forward.tangents[step_index],
                )[0][1]
            ),
            initial_covector=_canonical_field(
                integrator.step_with_adjoint(
                    forward.states[step_index],
                    probe,
                )[0][1]
            ),
        )
        for step_index in (0, integration.step_count // 2)
    )
    unit_shear = unit_shear_control(integration, shear)
    raw_tangent = retraction_derivative(operators, initial, direction)
    run_token = _member_token(integration.run_id)
    raw_direction = construct_normalized_direction(
        operators,
        G2AdjointDirectionConstructionRequest(
            schedule_run_id=integration.run_id,
            length_scale=None,
            direction_id=f"{run_token}_d_raw",
            direction_role=G2AdjointDirectionRole.RETRACTION_D_RAW,
            source_member_name=f"{run_token}_t_raw_hat",
            direction_member_name=f"{run_token}_d_raw_hat",
            source_tangent=raw_tangent,
        ),
    )
    geometries = (
        h1_projected_gradient(
            operators,
            integration.run_id,
            initial,
            objective.covectors[0],
            G2_ADJOINT_H1_LENGTHS[0],
        ),
        h1_projected_gradient(
            operators,
            integration.run_id,
            initial,
            objective.covectors[0],
            G2_ADJOINT_H1_LENGTHS[1],
        ),
    )
    return G2AdjointScheduleNumerics(
        integration=integration,
        forward=forward,
        arbitrary_reverse=arbitrary,
        objective_reverse=objective,
        local_step_fields=(local_step_fields[0], local_step_fields[1]),
        unit_shear=unit_shear,
        geometries=geometries,
        raw_retraction_tangent=raw_tangent,
        raw_direction=raw_direction,
        wall_time=perf_counter() - started,
    )


def build_g2_adjoint_numerical_graph(
    config: G2AdjointConfig,
) -> G2AdjointNumericalGraph:
    gate8a_fixtures, fixture_members = build_g2_adjoint_fixture_members(config)
    gate8a_by_name = {name: field for name, field in gate8a_fixtures}
    fixture_by_name = {name: field for name, _, field in fixture_members}
    initial = gate8a_by_name["nonlinear_initial_hat"]
    direction = gate8a_by_name["nonlinear_direction_hat"]
    probe = fixture_by_name["connected_rank_three_probe_hat"]
    shear = gate8a_by_name["shear_initial_hat"]
    original_fixture_hashes = tuple(_field_digest(field) for _, field in gate8a_fixtures)
    schedules: list[G2AdjointScheduleNumerics] = []
    structure_fields: list[G2AdjointStructureField] = []
    result_members: list[G2AdjointFieldMember] = []
    for integration in config.integrations:
        schedule = build_g2_adjoint_schedule_numerics(
            integration,
            initial,
            direction,
            probe,
            shear,
        )
        schedules.append(schedule)
        retained_members = _schedule_result_members(schedule)
        result_members.extend(retained_members)
        structure_fields.extend(_schedule_structure_fields(schedule, retained_members))
    if tuple(_field_digest(field) for _, field in gate8a_fixtures) != original_fixture_hashes:
        raise RuntimeError("Gate 8B numerical graph mutated the regenerated Gate 8A fixtures")
    contamination = _projection_contamination(SpectralOperators(config.integrations[-1]))
    raw_fixtures = tuple(
        (
            f"raw_contaminated_{name}",
            G2AdjointArchiveMemberDisposition.RAW_CONTAMINATION,
            _canonical_field(field + contamination),
        )
        for name, field in (
            ("state_hat", initial),
            ("direction_hat", direction),
            ("covector_hat", probe),
        )
    )
    all_fixture_members = (*fixture_members, *raw_fixtures)
    structure_fields = [*_fixture_structure_fields(all_fixture_members), *structure_fields]
    return G2AdjointNumericalGraph(
        gate8a_fixtures=gate8a_fixtures,
        fixture_members=all_fixture_members,
        schedules=(schedules[0], schedules[1], schedules[2]),
        structure_fields=tuple(structure_fields),
        result_members=tuple(result_members),
    )


def _pairing_primitives(
    operators: SpectralOperators,
    left_vector: FourierVelocityField,
    left_covector: FourierVelocityField,
    right_vector: FourierVelocityField,
    right_covector: FourierVelocityField,
) -> G2AdjointPairingPrimitives:
    return G2AdjointPairingPrimitives(
        left_pairing=operators.energy_inner_product(left_vector, left_covector),
        right_pairing=operators.energy_inner_product(right_vector, right_covector),
        left_vector_norm=real_norm(operators, left_vector),
        left_covector_norm=real_norm(operators, left_covector),
        right_vector_norm=real_norm(operators, right_vector),
        right_covector_norm=real_norm(operators, right_covector),
    )


def _pairing_evidence(
    gate_id: G2AdjointGateId,
    kind: G2AdjointPairingKind,
    integration: G2AdjointIntegrationConfig,
    step_index: StepIndex | None,
    fields: tuple[
        FourierVelocityField,
        FourierVelocityField,
        FourierVelocityField,
        FourierVelocityField,
    ],
) -> G2AdjointPairingEvidence:
    operators = FixedStepIntegratingFactorRK4(integration).operators
    left_vector, left_covector, right_vector, right_covector = fields
    uses_probe = kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE
    return G2AdjointEvidenceFactory.pairing(
        G2AdjointPairingPrimitivesInput(
            gate_id=gate_id,
            kind=kind,
            schedule_run_id=integration.run_id,
            step_index=step_index,
            probe_id=(G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID if uses_probe else None),
            probe_role=(G2AdjointProbeRole.CONNECTED_RANK_THREE if uses_probe else None),
            direction_id=G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
            direction_role=G2AdjointDirectionRole.GATE8A_H_RAW,
            primitives=_pairing_primitives(
                operators,
                left_vector,
                left_covector,
                right_vector,
                right_covector,
            ),
            left_action_norm=real_norm(operators, left_vector),
            right_action_norm=real_norm(operators, right_covector),
        )
    )


def _local_pairings(
    schedule: G2AdjointScheduleNumerics,
    probe: FourierVelocityField,
) -> tuple[G2AdjointPairingEvidence, ...]:
    integrator = FixedStepIntegratingFactorRK4(schedule.integration)
    pairings: list[G2AdjointPairingEvidence] = []
    for step_index in (0, schedule.integration.step_count // 2):
        state = schedule.forward.states[step_index]
        direction = schedule.forward.tangents[step_index]
        tangent_action = integrator.operators.linearized_nonlinear_hat(state, direction)
        adjoint_action = integrator.operators.adjoint_linearized_nonlinear_hat(state, probe)
        pairings.append(
            _pairing_evidence(
                f"{schedule.integration.run_id}:nonlinear:{step_index}",
                G2AdjointPairingKind.NONLINEAR_TRANSPOSE,
                schedule.integration,
                step_index,
                (tangent_action, probe, direction, adjoint_action),
            )
        )
    for local in schedule.local_step_fields:
        step_index = local.step_index
        direction = schedule.forward.tangents[step_index]
        pairings.append(
            _pairing_evidence(
                f"{schedule.integration.run_id}:one_step:{step_index}",
                G2AdjointPairingKind.ONE_STEP_TRANSPOSE,
                schedule.integration,
                step_index,
                (local.tangent_terminal, probe, direction, local.initial_covector),
            )
        )
    pairings.append(
        _pairing_evidence(
            f"{schedule.integration.run_id}:trajectory:arbitrary",
            G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
            schedule.integration,
            None,
            (
                schedule.forward.tangents[-1],
                schedule.arbitrary_reverse.covectors[-1],
                schedule.forward.tangents[0],
                schedule.arbitrary_reverse.covectors[0],
            ),
        )
    )
    pairings.append(
        _pairing_evidence(
            f"{schedule.integration.run_id}:trajectory:terminal_enstrophy",
            G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
            schedule.integration,
            None,
            (
                schedule.forward.tangents[-1],
                schedule.objective_reverse.covectors[-1],
                schedule.forward.tangents[0],
                schedule.objective_reverse.covectors[0],
            ),
        )
    )
    return tuple(pairings)


def nonlinear_pairing(
    integration: G2AdjointIntegrationConfig,
    forward: G2AdjointForwardTrajectory,
    step_index: StepIndex,
    probe: FourierVelocityField,
) -> G2AdjointPairingEvidence:
    operators = FixedStepIntegratingFactorRK4(integration).operators
    state = forward.states[step_index]
    direction = forward.tangents[step_index]
    tangent_action = operators.linearized_nonlinear_hat(state, direction)
    adjoint_action = operators.adjoint_linearized_nonlinear_hat(state, probe)
    return _pairing_evidence(
        f"{integration.run_id}:nonlinear:{step_index}",
        G2AdjointPairingKind.NONLINEAR_TRANSPOSE,
        integration,
        step_index,
        (tangent_action, probe, direction, adjoint_action),
    )


def nonlinear_finite_difference_family(
    integration: G2AdjointIntegrationConfig,
    forward: G2AdjointForwardTrajectory,
    step_index: StepIndex,
    probe: FourierVelocityField,
    pairing: G2AdjointPairingEvidence,
) -> G2AdjointFiniteDifferenceFamily:
    if pairing.kind is not G2AdjointPairingKind.NONLINEAR_TRANSPOSE:
        raise ValueError("Gate 8B nonlinear finite difference requires its transpose pairing")
    integrator = FixedStepIntegratingFactorRK4(integration)
    operators = integrator.operators
    state = forward.states[step_index]
    direction = forward.tangents[step_index]
    plus_minus = tuple(
        (
            epsilon,
            operators.energy_inner_product(
                probe,
                operators.nonlinear_hat(state + epsilon * direction),
            ),
            operators.energy_inner_product(
                probe,
                operators.nonlinear_hat(state - epsilon * direction),
            ),
        )
        for epsilon in G2_ADJOINT_EPSILONS
    )
    samples = _finite_difference_samples(
        f"{integration.run_id}:nonlinear_fd:{step_index}",
        G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE,
        plus_minus,
        pairing.primitives.reference_derivative,
        pairing.primitives.scale,
    )
    return G2AdjointEvidenceFactory.finite_difference_family(
        G2AdjointFiniteDifferenceFamilyPrimitives(
            gate_id=f"{integration.run_id}:nonlinear_fd:{step_index}",
            kind=G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE,
            schedule_run_id=integration.run_id,
            step_index=step_index,
            pairing_gate_id=pairing.gate_id,
            direction_id=G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
            direction_role=G2AdjointDirectionRole.GATE8A_H_RAW,
            length_scale=None,
            terminal_enstrophy=None,
            operator_pairing_scale=pairing.primitives.scale,
            samples=samples,
        )
    )


def _objective(
    integration: G2AdjointIntegrationConfig,
    initial: FourierVelocityField,
) -> Enstrophy:
    integrator = FixedStepIntegratingFactorRK4(integration)
    state = _canonical_field(integrator.operators.project(initial))
    for _ in range(integration.step_count):
        state = _canonical_field(integrator.step(state))
    return enstrophy(integrator.operators, state)


def unconstrained_objective_finite_difference_family(
    integration: G2AdjointIntegrationConfig,
    forward: G2AdjointForwardTrajectory,
    pairing: G2AdjointPairingEvidence,
) -> G2AdjointFiniteDifferenceFamily:
    if pairing.kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE:
        raise ValueError("Gate 8B objective finite difference requires the K-terminal pairing")
    initial = forward.states[0]
    direction = forward.tangents[0]
    plus_minus = tuple(
        (
            epsilon,
            _objective(integration, initial + epsilon * direction),
            _objective(integration, initial - epsilon * direction),
        )
        for epsilon in G2_ADJOINT_EPSILONS
    )
    terminal_enstrophy = enstrophy(
        FixedStepIntegratingFactorRK4(integration).operators,
        forward.states[-1],
    )
    samples = _finite_difference_samples(
        f"{integration.run_id}:objective_fd",
        G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE,
        plus_minus,
        pairing.primitives.reference_derivative,
        terminal_enstrophy,
    )
    return G2AdjointEvidenceFactory.finite_difference_family(
        G2AdjointFiniteDifferenceFamilyPrimitives(
            gate_id=f"{integration.run_id}:objective_fd",
            kind=G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE,
            schedule_run_id=integration.run_id,
            step_index=None,
            pairing_gate_id=None,
            direction_id=G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
            direction_role=G2AdjointDirectionRole.GATE8A_H_RAW,
            length_scale=None,
            terminal_enstrophy=terminal_enstrophy,
            operator_pairing_scale=None,
            samples=samples,
        )
    )


def manifold_objective_finite_difference_family(
    integration: G2AdjointIntegrationConfig,
    forward: G2AdjointForwardTrajectory,
    l2_gradient: FourierVelocityField,
    direction: G2AdjointDirectionConstruction,
) -> G2AdjointFiniteDifferenceFamily:
    operators = FixedStepIntegratingFactorRK4(integration).operators
    initial = forward.states[0]
    plus_minus = tuple(
        (
            epsilon,
            _objective(
                integration,
                retract_to_enstrophy(operators, initial, epsilon * direction.direction),
            ),
            _objective(
                integration,
                retract_to_enstrophy(operators, initial, -epsilon * direction.direction),
            ),
        )
        for epsilon in G2_ADJOINT_EPSILONS
    )
    terminal_enstrophy = _direct_projected_enstrophy(operators, forward.states[-1])
    identity = direction.evidence
    kind = (
        G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION
        if identity.length_scale is None
        else G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION
    )
    reference = operators.energy_inner_product(l2_gradient, direction.direction)
    samples = _finite_difference_samples(
        f"{integration.run_id}:manifold_fd:{identity.direction_role.value}",
        kind,
        plus_minus,
        reference,
        terminal_enstrophy,
    )
    return G2AdjointEvidenceFactory.finite_difference_family(
        G2AdjointFiniteDifferenceFamilyPrimitives(
            gate_id=f"{integration.run_id}:manifold_fd:{identity.direction_role.value}",
            kind=kind,
            schedule_run_id=integration.run_id,
            step_index=None,
            pairing_gate_id=None,
            direction_id=identity.direction_id,
            direction_role=identity.direction_role,
            length_scale=identity.length_scale,
            terminal_enstrophy=terminal_enstrophy,
            operator_pairing_scale=None,
            samples=samples,
        )
    )


def build_schedule_science(
    schedule: G2AdjointScheduleNumerics,
    fixtures: G2AdjointScienceFixtures,
) -> G2AdjointScheduleScience:
    operators = FixedStepIntegratingFactorRK4(schedule.integration).operators
    pairings = _local_pairings(schedule, fixtures.probe.probe)
    shear = shear_controls(
        schedule.integration,
        schedule.unit_shear,
        fixtures.archived_shear,
        fixtures.sparse_sine,
        fixtures.sparse_cosine,
    )
    normal = terminal_enstrophy_covector(operators, schedule.forward.states[0])
    tangencies = (
        tangency_evidence(
            operators,
            schedule.integration.run_id,
            None,
            normal,
            schedule.raw_direction.direction,
        ),
        *(
            tangency_evidence(
                operators,
                schedule.integration.run_id,
                geometry.length_scale,
                normal,
                geometry.projected_gradient,
            )
            for geometry in schedule.geometries
        ),
    )
    projected_directions = tuple(
        geometry.normalized for geometry in schedule.geometries if geometry.normalized is not None
    )
    directions = (schedule.raw_direction, *projected_directions)
    riesz_identities = tuple(
        riesz_evidence(
            operators,
            schedule.integration.run_id,
            geometry,
            schedule.objective_reverse.covectors[0],
            direction,
        )
        for geometry in schedule.geometries
        for direction in directions
    )
    field_identities = (
        shear.unit.field_identity,
        *(
            tangent_projection_identity(
                operators,
                schedule.integration.run_id,
                geometry,
            )
            for geometry in schedule.geometries
        ),
    )
    finite_differences = (
        nonlinear_finite_difference_family(
            schedule.integration,
            schedule.forward,
            0,
            fixtures.probe.probe,
            pairings[0],
        ),
        nonlinear_finite_difference_family(
            schedule.integration,
            schedule.forward,
            schedule.integration.step_count // 2,
            fixtures.probe.probe,
            pairings[1],
        ),
        unconstrained_objective_finite_difference_family(
            schedule.integration,
            schedule.forward,
            pairings[5],
        ),
        *(
            manifold_objective_finite_difference_family(
                schedule.integration,
                schedule.forward,
                schedule.objective_reverse.covectors[0],
                direction,
            )
            for direction in directions
        ),
    )
    return G2AdjointScheduleScience(
        pairings=pairings,
        tangencies=tangencies,
        riesz_identities=riesz_identities,
        field_identities=field_identities,
        analytic_zero_controls=shear.analytic_zeros,
        projected_gradient_nonvacuities=tuple(
            gradient_nonvacuity_evidence(
                operators,
                schedule.integration.run_id,
                geometry,
            )
            for geometry in schedule.geometries
        ),
        retractions=tuple(
            retraction_evidence(
                operators,
                schedule.integration.run_id,
                schedule.forward.states[0],
                direction,
            )
            for direction in directions
        ),
        finite_differences=finite_differences,
        exact_targets=shear.exact_targets,
        terminal_enstrophy=G2AdjointTerminalEnstrophyEvidence(
            schedule_run_id=schedule.integration.run_id,
            initial_enstrophy=_direct_projected_enstrophy(
                operators,
                schedule.forward.states[0],
            ),
            terminal_enstrophy=_direct_projected_enstrophy(
                operators,
                schedule.forward.states[-1],
            ),
        ),
    )


def build_g2_adjoint_scientific_computation(
    graph: G2AdjointNumericalGraph,
) -> G2AdjointScientificComputation:
    config = frozen_g2_adjoint_config()
    probe = build_connected_rank_three_probe(config)
    fixture_fields = {name: field for name, _, field in graph.fixture_members}
    if fixture_fields["connected_rank_three_probe_hat"].tobytes(order="C") != (
        probe.probe.tobytes(order="C")
    ):
        raise RuntimeError("Gate 8B probe archive field drifted before scientific evidence")
    gate8a_fields = {name: field for name, field in graph.gate8a_fixtures}
    science_fixtures = G2AdjointScienceFixtures(
        archived_shear=gate8a_fields["shear_initial_hat"],
        sparse_sine=fixture_fields["sparse_sine_shear_hat"],
        sparse_cosine=fixture_fields["sparse_cosine_shear_hat"],
        probe=probe,
    )
    schedules: list[G2AdjointScheduleScience] = []
    wall_times: list[G2AdjointScheduleWallTime] = []
    for schedule in graph.schedules:
        started = perf_counter()
        schedules.append(build_schedule_science(schedule, science_fixtures))
        wall_times.append(
            G2AdjointScheduleWallTime(
                schedule_run_id=schedule.integration.run_id,
                wall_time=schedule.wall_time + perf_counter() - started,
            )
        )
    operators = FixedStepIntegratingFactorRK4(graph.schedules[0].integration).operators
    categorical = (
        sparse_shear_coefficient_evidence(
            science_fixtures.sparse_sine,
            "sparse_sine_shear",
            "sine",
        ),
        sparse_shear_coefficient_evidence(
            science_fixtures.sparse_cosine,
            "sparse_cosine_shear",
            "cosine",
        ),
    )
    raw_tangent_fields = tuple(
        G2AdjointRawTangentFields(
            schedule_run_id=schedule.integration.run_id,
            normalized_direction_id=schedule.raw_direction.evidence.direction_id,
            direction_role=G2AdjointDirectionRole.RETRACTION_D_RAW,
            source_tangent=schedule.raw_direction.evidence.source_tangent_archive_link,
            source_tangent_enstrophy=(schedule.raw_direction.evidence.source_tangent_enstrophy),
            recomputed_source_tangent_enstrophy=_direct_projected_enstrophy(
                FixedStepIntegratingFactorRK4(schedule.integration).operators,
                schedule.raw_retraction_tangent,
            ),
        )
        for schedule in graph.schedules
    )
    evidence = G2AdjointScientificEvidence(
        probe=probe.evidence,
        gram_separation=gram_evidence(
            operators,
            graph.schedules[0].raw_direction.direction,
            probe,
        ),
        pairings=tuple(item for schedule in schedules for item in schedule.pairings),
        tangencies=tuple(item for schedule in schedules for item in schedule.tangencies),
        riesz_identities=tuple(
            item for schedule in schedules for item in schedule.riesz_identities
        ),
        field_identities=tuple(
            item for schedule in schedules for item in schedule.field_identities
        ),
        analytic_zero_controls=tuple(
            item for schedule in schedules for item in schedule.analytic_zero_controls
        ),
        categorical_coefficients=categorical,
        structures=tuple(
            structure_evidence(operators, structure) for structure in graph.structure_fields
        ),
        projected_gradient_fields=(
            graph.schedules[0].geometries[0].field_evidence,
            graph.schedules[0].geometries[1].field_evidence,
            graph.schedules[1].geometries[0].field_evidence,
            graph.schedules[1].geometries[1].field_evidence,
            graph.schedules[2].geometries[0].field_evidence,
            graph.schedules[2].geometries[1].field_evidence,
        ),
        projected_gradient_nonvacuities=tuple(
            item for schedule in schedules for item in schedule.projected_gradient_nonvacuities
        ),
        projected_gradient_availabilities=(
            graph.schedules[0].geometries[0].availability,
            graph.schedules[0].geometries[1].availability,
            graph.schedules[1].geometries[0].availability,
            graph.schedules[1].geometries[1].availability,
            graph.schedules[2].geometries[0].availability,
            graph.schedules[2].geometries[1].availability,
        ),
        raw_tangent_fields=(
            raw_tangent_fields[0],
            raw_tangent_fields[1],
            raw_tangent_fields[2],
        ),
        normalized_directions=tuple(
            direction.evidence
            for schedule in graph.schedules
            for direction in (
                schedule.raw_direction,
                *(
                    geometry.normalized
                    for geometry in schedule.geometries
                    if geometry.normalized is not None
                ),
            )
        ),
        retractions=tuple(item for schedule in schedules for item in schedule.retractions),
        finite_differences=tuple(
            item for schedule in schedules for item in schedule.finite_differences
        ),
        exact_targets=tuple(item for schedule in schedules for item in schedule.exact_targets),
        terminal_enstrophies=(
            schedules[0].terminal_enstrophy,
            schedules[1].terminal_enstrophy,
            schedules[2].terminal_enstrophy,
        ),
    )
    return G2AdjointScientificComputation(
        evidence=evidence,
        wall_times=(wall_times[0], wall_times[1], wall_times[2]),
    )


def build_g2_adjoint_scientific_evidence(
    graph: G2AdjointNumericalGraph,
) -> G2AdjointScientificEvidence:
    return build_g2_adjoint_scientific_computation(graph).evidence


def _finite_difference_samples(
    gate_prefix: G2AdjointGateId,
    kind: G2AdjointFiniteDifferenceKind,
    plus_minus: tuple[tuple[FiniteDifferenceEpsilon, float, float], ...],
    reference: float,
    padding_scale: float,
) -> tuple[
    G2AdjointFiniteDifferenceSample,
    G2AdjointFiniteDifferenceSample,
    G2AdjointFiniteDifferenceSample,
    G2AdjointFiniteDifferenceSample,
    G2AdjointFiniteDifferenceSample,
]:
    samples = tuple(
        G2AdjointEvidenceFactory.finite_difference_sample(
            G2AdjointFiniteDifferenceSamplePrimitives(
                gate_id=f"{gate_prefix}:epsilon:{epsilon:.17g}",
                kind=kind,
                epsilon=epsilon,
                plus_functional=plus,
                minus_functional=minus,
                reference_derivative=reference,
                padding_scale=max(
                    abs((plus - minus) / (2.0 * epsilon)),
                    abs(reference),
                    padding_scale,
                    1.0e-30,
                ),
            )
        )
        for epsilon, plus, minus in plus_minus
    )
    return samples[0], samples[1], samples[2], samples[3], samples[4]


def _write_array_member(
    archive: ZipFile,
    name: G2AdjointArchiveMemberName,
    field: FourierVelocityField,
) -> None:
    member = ZipInfo(f"{name}.npy", date_time=ZIP_MEMBER_TIMESTAMP)
    member.compress_type = ZIP_STORED
    member.create_system = 3
    member.external_attr = ZIP_EXTERNAL_ATTRIBUTES
    with archive.open(member, mode="w", force_zip64=True) as destination:
        np.save(destination, field, allow_pickle=False)


def write_canonical_g2_adjoint_archive(
    path: EvidenceDirectory,
    role: Literal["fixtures", "results"],
    artifact_path: ArtifactPath,
    members: G2AdjointFieldMembers,
) -> G2AdjointArchiveEvidence:
    names = tuple(name for name, _, _ in members)
    if not names or len(names) != len(set(names)):
        raise ValueError("Gate 8B archive writer requires unique ordered members")
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Gate 8B archive already exists: {path}")
    if any(
        field.shape != (3, G2_ADJOINT_GRID_SIZE, G2_ADJOINT_GRID_SIZE, G2_ADJOINT_GRID_SIZE)
        or field.dtype.str != ARCHIVE_DTYPE.str
        or not field.flags.c_contiguous
        for _, _, field in members
    ):
        raise ValueError("Gate 8B archive field shape, dtype, endian, or layout drifted")
    archive_members: list[G2AdjointArchiveMember] = []
    with ZipFile(path, mode="x", compression=ZIP_STORED, allowZip64=True) as archive:
        for name, disposition, field in members:
            _write_array_member(archive, name, field)
            archive_members.append(
                G2AdjointArchiveMember(
                    name=name,
                    disposition=disposition,
                    shape=(3, 32, 32, 32),
                    dtype="<c16",
                    layout=ARCHIVE_LAYOUT,
                    index_order=ARCHIVE_INDEX_ORDER,
                    contiguity=ARCHIVE_CONTIGUITY,
                    byte_sha256=_field_digest(field),
                )
            )
    with path.open("rb") as handle:
        os.fsync(handle.fileno())
    return G2AdjointArchiveEvidence(
        role=role,
        path=artifact_path,
        archive_format=ARCHIVE_FORMAT,
        sha256=sha256_file(path),
        members=tuple(archive_members),
    )


def read_and_verify_g2_adjoint_archive(
    evidence: G2AdjointArchiveEvidence,
    path: EvidenceDirectory,
) -> G2AdjointFieldMembers:
    if path.is_symlink() or not path.is_file() or sha256_file(path) != evidence.sha256:
        raise RuntimeError("Gate 8B archive digest or file identity drifted")
    expected_zip_names = tuple(f"{member.name}.npy" for member in evidence.members)
    with ZipFile(path, mode="r") as raw_archive:
        archive_members = tuple(raw_archive.infolist())
        if tuple(member.filename for member in archive_members) != expected_zip_names:
            raise RuntimeError("Gate 8B archive ZIP member order drifted")
        if raw_archive.comment or any(
            member.compress_type != ZIP_STORED
            or member.date_time != ZIP_MEMBER_TIMESTAMP
            or member.create_system != 3
            or member.external_attr != ZIP_EXTERNAL_ATTRIBUTES
            or member.create_version != ZIP64_VERSION
            or member.extract_version != ZIP64_VERSION
            or member.flag_bits != 0
            or member.extra
            or member.comment
            or member.internal_attr != 0
            for member in archive_members
        ):
            raise RuntimeError("Gate 8B archive ZIP metadata drifted")
    loaded_members: list[G2AdjointFieldMember] = []
    with np.load(path, allow_pickle=False) as archive:
        if tuple(archive.files) != tuple(member.name for member in evidence.members):
            raise RuntimeError("Gate 8B archive NumPy member order drifted")
        for member in evidence.members:
            field = archive[member.name]
            if (
                field.shape != member.shape
                or field.dtype.str != member.dtype
                or not field.flags.c_contiguous
                or _field_digest(field) != member.byte_sha256
            ):
                raise RuntimeError("Gate 8B archive member schema or coefficient digest drifted")
            loaded_members.append((member.name, member.disposition, field.copy()))
    canonical_bytes = BytesIO()
    with ZipFile(canonical_bytes, mode="w", compression=ZIP_STORED, allowZip64=True) as archive:
        for name, _, field in loaded_members:
            _write_array_member(archive, name, field)
    if sha256(canonical_bytes.getvalue()).hexdigest() != evidence.sha256:
        raise RuntimeError("Gate 8B archive is not the canonical byte representation")
    return tuple(loaded_members)


def require_exact_g2_adjoint_members(
    recorded: G2AdjointFieldMembers,
    regenerated: G2AdjointFieldMembers,
) -> GatePassedFlag:
    recorded_identities = tuple((name, disposition) for name, disposition, _ in recorded)
    regenerated_identities = tuple((name, disposition) for name, disposition, _ in regenerated)
    if recorded_identities != regenerated_identities:
        raise RuntimeError("Gate 8B replay archive member identity or order drifted")
    if any(
        actual.shape != expected.shape
        or actual.dtype.str != expected.dtype.str
        or not actual.flags.c_contiguous
        or not expected.flags.c_contiguous
        or actual.tobytes(order="C") != expected.tobytes(order="C")
        for (_, _, actual), (_, _, expected) in zip(recorded, regenerated, strict=True)
    ):
        raise RuntimeError("Gate 8B replay archive member coefficient bytes drifted")
    return True


def _safe_git_environment() -> dict[NonblankText, NonblankText]:
    dangerous_names = tuple(
        name
        for name in os.environ
        if name in DANGEROUS_GIT_ENVIRONMENT_NAMES
        or name.startswith(DANGEROUS_GIT_ENVIRONMENT_PREFIXES)
    )
    if dangerous_names:
        raise RuntimeError("Gate 8B authorization rejected injected Git environment")
    environment: dict[NonblankText, NonblankText] = {}
    environment["PATH"] = os.environ.get("PATH", "/usr/bin:/bin")
    environment["HOME"] = os.environ.get("HOME", "/nonexistent")
    environment["GIT_CONFIG_NOSYSTEM"] = "1"
    environment["GIT_CONFIG_GLOBAL"] = os.devnull
    environment["GIT_CONFIG_SYSTEM"] = os.devnull
    environment["GIT_TERMINAL_PROMPT"] = "0"
    environment["GIT_NO_REPLACE_OBJECTS"] = "1"
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    environment["LC_ALL"] = "C"
    return environment


def _run_raw_git(request: _GitCommandRequest) -> _GitCommandResult:
    command = (
        "git",
        "--no-replace-objects",
        "-c",
        "core.hooksPath=/dev/null",
        "-C",
        request.repository_root.as_posix(),
        *request.arguments,
    )
    completed = subprocess.run(
        command,
        check=False,
        capture_output=True,
        env=_safe_git_environment(),
        input=request.stdin,
    )
    if completed.returncode not in request.accepted_return_codes:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Gate 8B raw Git observation failed: {detail}")
    return _GitCommandResult(
        stdout=completed.stdout,
        stderr=completed.stderr,
        return_code=completed.returncode,
    )


def _raw_git(
    repository_root: EvidenceDirectory,
    arguments: _GitArguments,
) -> BinaryContent:
    return _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=arguments,
        )
    ).stdout


def _strict_ascii_line(payload: BinaryContent, label: NonblankText) -> NonblankText:
    try:
        value = payload.decode("ascii")
    except UnicodeDecodeError as error:
        raise RuntimeError(f"Gate 8B {label} is not ASCII") from error
    if not value.endswith("\n") or "\n" in value[:-1] or "\r" in value:
        raise RuntimeError(f"Gate 8B {label} is not one canonical line")
    return value[:-1]


def _reject_duplicate_json_pairs(
    pairs: list[tuple[NonblankText, object]],
) -> dict[NonblankText, object]:
    result: dict[NonblankText, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_nonfinite_json_constant(value: NonblankText) -> None:
    raise ValueError(f"nonfinite JSON constant: {value}")


def _strict_authorization_manifest(
    message: BinaryContent,
) -> G2AdjointAuthorizationManifest:
    if not message.endswith(b"\n") or message.endswith(b"\n\n") or b"\r" in message:
        raise RuntimeError("Gate 8B authorization tag message framing drifted")
    canonical_json = message[:-1]
    try:
        json.loads(
            canonical_json,
            object_pairs_hook=_reject_duplicate_json_pairs,
            parse_constant=_reject_nonfinite_json_constant,
        )
        manifest = G2AdjointAuthorizationManifest.model_validate_json(
            canonical_json,
            strict=True,
        )
    except (UnicodeDecodeError, ValueError) as error:
        raise RuntimeError("Gate 8B authorization manifest is not strict JSON") from error
    if manifest.canonical_json_bytes() != canonical_json:
        raise RuntimeError("Gate 8B authorization manifest is not canonical JSON")
    return manifest


def _strict_final_literals_from_amendment_bytes(
    amendment: BinaryContent,
) -> G2AdjointFinalLiteralCandidate:
    authority = G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    if authority is None:
        raise RuntimeError("Gate 8B v2 final-literal authority is not compiled")
    if (
        amendment.count(FINAL_LITERALS_JSON_FENCE_OPEN) != 1
        or amendment.count(FINAL_LITERALS_JSON_FENCE_CLOSE) != 1
    ):
        raise RuntimeError("Gate 8B final-literal amendment fence drifted")
    _, payload_and_suffix = amendment.split(FINAL_LITERALS_JSON_FENCE_OPEN, maxsplit=1)
    payload, _ = payload_and_suffix.split(FINAL_LITERALS_JSON_FENCE_CLOSE, maxsplit=1)
    if (
        len(payload) != authority.payload_length
        or sha256(payload).hexdigest() != authority.payload_sha256
    ):
        raise RuntimeError("Gate 8B final-literal payload identity drifted")
    try:
        return G2AdjointFinalLiteralCandidate.from_canonical_json_line(payload)
    except ValueError as error:
        raise RuntimeError("Gate 8B final-literal payload is not canonical") from error


def load_g2_adjoint_v1_final_literals(
    repository_root: EvidenceDirectory,
) -> G2AdjointV1FinalLiteralCandidate:
    amendment_path = repository_root.joinpath(
        *PurePosixPath(G2_ADJOINT_V1_FINAL_LITERALS_PATH).parts
    )
    if amendment_path.is_symlink() or not amendment_path.is_file():
        raise RuntimeError("Gate 8B v1 final-literal amendment is not a regular file")
    amendment = amendment_path.read_bytes()
    if sha256(amendment).hexdigest() != G2_ADJOINT_V1_FINAL_LITERALS_SHA256:
        raise RuntimeError("Gate 8B v1 final-literal amendment digest drifted")
    if (
        amendment.count(FINAL_LITERALS_JSON_FENCE_OPEN) != 1
        or amendment.count(FINAL_LITERALS_JSON_FENCE_CLOSE) != 1
    ):
        raise RuntimeError("Gate 8B v1 final-literal amendment fence drifted")
    _, payload_and_suffix = amendment.split(FINAL_LITERALS_JSON_FENCE_OPEN, maxsplit=1)
    payload, _ = payload_and_suffix.split(FINAL_LITERALS_JSON_FENCE_CLOSE, maxsplit=1)
    if (
        len(payload) != G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_LENGTH
        or sha256(payload).hexdigest() != G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_SHA256
    ):
        raise RuntimeError("Gate 8B v1 final-literal payload identity drifted")
    try:
        return G2AdjointV1FinalLiteralCandidate.from_canonical_json_line(payload)
    except ValueError as error:
        raise RuntimeError("Gate 8B v1 final-literal payload is not canonical") from error


def require_g2_adjoint_preregistration_locks(
    repository_root: EvidenceDirectory,
) -> GatePassedFlag:
    if tuple(path for path, _ in G2_ADJOINT_PREREGISTRATION_LOCKS) != (
        _G2_ADJOINT_PREREGISTRATION_PATHS
    ):
        raise RuntimeError("Gate 8B preregistration lock path order drifted")
    for path, expected_digest in G2_ADJOINT_PREREGISTRATION_LOCKS:
        actual = repository_root.joinpath(*PurePosixPath(path).parts)
        if actual.is_symlink() or not actual.is_file() or sha256_file(actual) != expected_digest:
            raise RuntimeError("Gate 8B preregistration file lock drifted")
    return True


def require_g2_adjoint_v2_source_closure_construction(
    repository_root: EvidenceDirectory,
) -> GatePassedFlag:
    v1_final_literals = load_g2_adjoint_v1_final_literals(repository_root)
    v1_paths = v1_final_literals.source_closure_paths
    expected = tuple(
        sorted(
            set((*v1_paths, *_G2_ADJOINT_V2_SOURCE_CLOSURE_ADDITIONS)),
            key=lambda path: path.encode("utf-8"),
        )
    )
    if (
        len(v1_paths) != 68
        or len(set(v1_paths)) != 68
        or v1_paths != tuple(sorted(v1_paths, key=lambda path: path.encode("utf-8")))
        or len(_G2_ADJOINT_V2_SOURCE_CLOSURE_ADDITIONS) != 9
        or len(set(_G2_ADJOINT_V2_SOURCE_CLOSURE_ADDITIONS)) != 9
        or len(expected) != 77
        or len(set(expected)) != 77
        or expected != G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS
    ):
        raise RuntimeError("Gate 8B v2 source closure construction drifted")
    return True


def load_g2_adjoint_final_literals(
    repository_root: EvidenceDirectory,
) -> G2AdjointFinalLiteralCandidate:
    authority = G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    if authority is None:
        raise RuntimeError("Gate 8B v2 final-literal authority is not compiled")
    amendment_path = repository_root.joinpath(*PurePosixPath(authority.path).parts)
    if amendment_path.is_symlink() or not amendment_path.is_file():
        raise RuntimeError("Gate 8B final-literal amendment is not a regular file")
    amendment = amendment_path.read_bytes()
    if sha256(amendment).hexdigest() != authority.amendment_sha256:
        raise RuntimeError("Gate 8B final-literal amendment digest drifted")
    candidate = _strict_final_literals_from_amendment_bytes(amendment)
    if (
        candidate.config.model_dump_json() != frozen_g2_adjoint_config().model_dump_json()
        or candidate.serialization_literals != build_g2_adjoint_final_literal_serialization()
        or candidate.retained_replay_command != G2_ADJOINT_REPLAY_COMMAND
    ):
        raise RuntimeError("Gate 8B final-literal source lock drifted")
    return candidate


def require_g2_adjoint_manifest_matches_final_literals(
    manifest: G2AdjointAuthorizationManifest,
    final_literals: G2AdjointFinalLiteralCandidate,
) -> GatePassedFlag:
    if (
        tuple(item.path for item in manifest.source_closure) != final_literals.source_closure_paths
        or manifest.effective_plan_locks[:-1] != final_literals.effective_plan_prefix_locks
        or manifest.final_literals_amendment_path != final_literals.final_literals_amendment_path
        or manifest.final_literals_amendment_sha256
        != (
            G2_ADJOINT_FINAL_LITERAL_AUTHORITY.amendment_sha256
            if G2_ADJOINT_FINAL_LITERAL_AUTHORITY is not None
            else None
        )
        or manifest.v1_preservation != final_literals.v1_preservation
        or manifest.production_command != final_literals.production_command
        or manifest.runtime_locks != final_literals.runtime_locks
        or manifest.git_preconditions != final_literals.git_preconditions
        or manifest.artifact_graph != final_literals.artifact_graph
        or manifest.final_literal_graph().model_dump_json().encode("utf-8")
        != final_literals.literal_graph.model_dump_json().encode("utf-8")
    ):
        raise RuntimeError("Gate 8B authorization manifest differs from final literals")
    return True


def _commit_epoch(
    repository_root: EvidenceDirectory,
    target_commit: GitRevision,
) -> G2AdjointGitCommitEpoch:
    raw_commit = _raw_git(repository_root, ("cat-file", "commit", target_commit))
    headers = raw_commit.split(b"\n\n", maxsplit=1)[0].splitlines()
    committer_headers = tuple(item for item in headers if item.startswith(b"committer "))
    if len(committer_headers) != 1:
        raise RuntimeError("Gate 8B authorization target commit header drifted")
    parts = committer_headers[0].rsplit(b" ", maxsplit=2)
    if len(parts) != 3 or not parts[1].isdigit() or not re.fullmatch(rb"[+-][0-9]{4}", parts[2]):
        raise RuntimeError("Gate 8B authorization target commit epoch drifted")
    return int(parts[1])


def _require_safe_git_repository(repository_root: EvidenceDirectory) -> None:
    config_names = tuple(
        item.decode("utf-8", errors="surrogateescape").lower()
        for item in _raw_git(
            repository_root,
            ("config", "--local", "--null", "--name-only", "--list"),
        ).split(b"\0")
        if item
    )
    if any(
        key in DANGEROUS_GIT_CONFIG_KEYS
        or key.startswith(("include.", "includeif."))
        or any(token in key for token in ("alternate", "graft", "replace"))
        for key in config_names
    ):
        raise RuntimeError("Gate 8B authorization rejected dangerous Git config")
    common_directory = Path(
        _strict_ascii_line(
            _raw_git(
                repository_root,
                ("rev-parse", "--path-format=absolute", "--git-common-dir"),
            ),
            "Git common directory",
        )
    )
    unsafe_files = (
        common_directory / "objects" / "info" / "alternates",
        common_directory / "info" / "grafts",
    )
    if any(path.exists() or path.is_symlink() for path in unsafe_files):
        raise RuntimeError("Gate 8B authorization rejected Git alternate or graft state")
    if _raw_git(
        repository_root,
        ("for-each-ref", "--format=%(refname)", "refs/replace/"),
    ):
        raise RuntimeError("Gate 8B authorization rejected Git replace refs")


def require_g2_adjoint_v1_preservation(
    repository_root: EvidenceDirectory,
    locks: G2AdjointV1PreservationLocks,
) -> GatePassedFlag:
    if locks != G2AdjointV1PreservationLocks.frozen():
        raise RuntimeError("Gate 8B v1 preservation lock graph drifted")
    historical_stage = repository_root / locks.historical_staging_path
    if historical_stage.exists() or historical_stage.is_symlink():
        raise RuntimeError("Gate 8B v1 historical staging path was recreated")
    for item in locks.preserved_files:
        path = repository_root.joinpath(*PurePosixPath(item.path).parts)
        if (
            path.is_symlink()
            or not path.is_file()
            or path.stat().st_size != item.byte_length
            or sha256_file(path) != item.sha256
        ):
            raise RuntimeError("Gate 8B v1 preserved file drifted")
    final_literals = repository_root.joinpath(*PurePosixPath(locks.final_literals_path).parts)
    if (
        final_literals.is_symlink()
        or not final_literals.is_file()
        or sha256_file(final_literals) != locks.final_literals_sha256
    ):
        raise RuntimeError("Gate 8B v1 final literals drifted")
    symbolic_ref = _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=("symbolic-ref", "-q", locks.authorization_ref),
            accepted_return_codes=(0, 1),
        )
    )
    if symbolic_ref.return_code == 0 or symbolic_ref.stdout:
        raise RuntimeError("Gate 8B v1 authorization ref is symbolic")
    tag_object_id = _strict_ascii_line(
        _raw_git(repository_root, ("show-ref", "--verify", "--hash", locks.authorization_ref)),
        "v1 authorization tag object ID",
    )
    if tag_object_id != locks.tag_object_id:
        raise RuntimeError("Gate 8B v1 authorization ref moved")
    if (
        _strict_ascii_line(
            _raw_git(repository_root, ("cat-file", "-t", tag_object_id)),
            "v1 authorization object type",
        )
        != "tag"
    ):
        raise RuntimeError("Gate 8B v1 authorization ref is not an annotated tag")
    raw_tag = _raw_git(repository_root, ("cat-file", "tag", tag_object_id))
    if sha256(raw_tag).hexdigest() != locks.raw_tag_sha256:
        raise RuntimeError("Gate 8B v1 raw authorization tag drifted")
    sections = raw_tag.split(b"\n\n", maxsplit=1)
    if len(sections) != 2 or not sections[1].endswith(b"\n"):
        raise RuntimeError("Gate 8B v1 authorization tag framing drifted")
    manifest_bytes = sections[1][:-1]
    if sha256(manifest_bytes).hexdigest() != locks.manifest_sha256:
        raise RuntimeError("Gate 8B v1 authorization manifest drifted")
    try:
        manifest = _G2AdjointV1ManifestProjection.model_validate_json(manifest_bytes, strict=True)
    except ValueError as error:
        raise RuntimeError("Gate 8B v1 authorization manifest is not strict JSON") from error
    if (
        manifest.target_commit != locks.production_commit
        or manifest.final_literals_amendment_path != locks.final_literals_path
        or manifest.final_literals_amendment_sha256 != locks.final_literals_sha256
        or manifest.source_closure_sha256 != locks.source_closure_sha256
    ):
        raise RuntimeError("Gate 8B v1 authorization manifest lock drifted")
    direct_header = f"object {locks.production_commit}".encode("ascii")
    if not sections[0].splitlines() or sections[0].splitlines()[0] != direct_header:
        raise RuntimeError("Gate 8B v1 authorization direct target drifted")
    peeled = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", f"{locks.authorization_ref}^{{}}")),
        "v1 authorization peeled target",
    )
    if peeled != locks.production_commit:
        raise RuntimeError("Gate 8B v1 authorization peeled target drifted")
    return True


def _require_authorization_artifact_absence(
    request: _G2AdjointAuthorizationObservationRequest,
) -> None:
    root = request.repository_root
    owned = set(request.owned_paths)
    marker = root.joinpath(*PurePosixPath(G2_ADJOINT_ATTEMPT_MARKER_PATH).parts)
    checkpoint = root.joinpath(*PurePosixPath(G2_ADJOINT_CHECKPOINT_DIRECTORY).parts)
    if G2_ADJOINT_ATTEMPT_MARKER_PATH not in owned and (marker.exists() or marker.is_symlink()):
        raise RuntimeError("Gate 8B authorization attempt marker already exists")
    if G2_ADJOINT_CHECKPOINT_DIRECTORY not in owned and (
        checkpoint.exists() or checkpoint.is_symlink()
    ):
        raise RuntimeError("Gate 8B authorization checkpoint already exists")
    allowed_staging = {
        path
        for path in owned
        if path.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) and "/" not in path
    }
    observed_staging = tuple(
        item.name
        for item in root.iterdir()
        if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
    )
    if not set(observed_staging).issubset(allowed_staging):
        raise RuntimeError("Gate 8B authorization staging path set drifted")
    if PYCACHE_PREFIX.exists() or PYCACHE_PREFIX.is_symlink():
        raise RuntimeError("Gate 8B authorization pycache path exists")


def _authorization_git_status(
    repository_root: EvidenceDirectory,
) -> G2AdjointGitStatusSnapshot:
    payload = _raw_git(
        repository_root,
        ("status", "--porcelain=v1", "-z", "--untracked-files=all"),
    ).decode("utf-8", errors="surrogateescape")
    return G2AdjointGitStatusSnapshot.from_porcelain_v1_z(payload)


def observe_g2_adjoint_external_authorization(
    request: _G2AdjointAuthorizationObservationRequest,
) -> G2AdjointAuthorizationEvidence:
    repository_root = request.repository_root.resolve(strict=True)
    if (
        request.repository_root.absolute() != repository_root
        or Path.cwd().resolve(strict=True) != repository_root
    ):
        raise RuntimeError("Gate 8B authorization repository root or working directory drifted")
    _require_safe_git_repository(repository_root)
    git_top_level = Path(
        _strict_ascii_line(
            _raw_git(
                repository_root,
                ("rev-parse", "--path-format=absolute", "--show-toplevel"),
            ),
            "Git top level",
        )
    )
    if git_top_level != repository_root:
        raise RuntimeError("Gate 8B authorization Git top level drifted")
    _require_authorization_artifact_absence(request)
    object_format = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", "--show-object-format")),
        "Git object format",
    )
    if object_format != "sha1":
        raise RuntimeError("Gate 8B authorization Git object format is not sha1")
    symbolic_head = _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=("symbolic-ref", "-q", "HEAD"),
            accepted_return_codes=(0, 1),
        )
    )
    if symbolic_head.return_code == 0 or symbolic_head.stdout:
        raise RuntimeError("Gate 8B authorization requires detached HEAD")
    target_commit = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", "--verify", "HEAD^{commit}")),
        "authorization target commit",
    )
    symbolic_ref = _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=("symbolic-ref", "-q", G2_ADJOINT_AUTHORIZATION_REF),
            accepted_return_codes=(0, 1),
        )
    )
    if symbolic_ref.return_code == 0 or symbolic_ref.stdout:
        raise RuntimeError("Gate 8B authorization ref is symbolic")
    tag_object_id = _strict_ascii_line(
        _raw_git(
            repository_root,
            ("show-ref", "--verify", "--hash", G2_ADJOINT_AUTHORIZATION_REF),
        ),
        "authorization tag object ID",
    )
    if (
        _strict_ascii_line(
            _raw_git(repository_root, ("cat-file", "-t", tag_object_id)),
            "authorization object type",
        )
        != "tag"
    ):
        raise RuntimeError("Gate 8B authorization ref is not an annotated tag")
    raw_tag = _raw_git(repository_root, ("cat-file", "tag", tag_object_id))
    sections = raw_tag.split(b"\n\n", maxsplit=1)
    if len(sections) != 2:
        raise RuntimeError("Gate 8B authorization tag framing drifted")
    manifest = _strict_authorization_manifest(sections[1])
    final_literals = load_g2_adjoint_final_literals(repository_root)
    require_g2_adjoint_manifest_matches_final_literals(manifest, final_literals)
    require_g2_adjoint_v1_preservation(repository_root, manifest.v1_preservation)
    header_lines = sections[0].splitlines()
    if not header_lines or not header_lines[0].startswith(b"object "):
        raise RuntimeError("Gate 8B authorization direct-target header drifted")
    try:
        direct_target = header_lines[0].removeprefix(b"object ").decode("ascii")
    except UnicodeDecodeError as error:
        raise RuntimeError("Gate 8B authorization direct target is not ASCII") from error
    peeled_target = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", f"{G2_ADJOINT_AUTHORIZATION_REF}^{{}}")),
        "authorization peeled target",
    )
    epoch = _commit_epoch(repository_root, target_commit)
    identity = G2AdjointAuthorizationRawTagIdentity(
        manifest=manifest,
        target_commit_epoch=epoch,
        raw_tag_bytes=raw_tag,
        tag_object_id=tag_object_id,
        raw_tag_sha256=sha256(raw_tag).hexdigest(),
        direct_target_commit=direct_target,
        peeled_target_commit=peeled_target,
    )
    reconstructed_object_id = sha1(
        f"tag {len(raw_tag)}\0".encode("ascii") + raw_tag,
        usedforsecurity=False,
    ).hexdigest()
    hash_object_id = _strict_ascii_line(
        _run_raw_git(
            _GitCommandRequest(
                repository_root=repository_root,
                arguments=("hash-object", "-t", "tag", "--stdin"),
                stdin=raw_tag,
            )
        ).stdout,
        "authorization hash-object identity",
    )
    if reconstructed_object_id != tag_object_id or hash_object_id != tag_object_id:
        raise RuntimeError("Gate 8B authorization tag object identity drifted")
    tags = tuple(
        item
        for item in _raw_git(repository_root, ("tag", "--points-at", "HEAD"))
        .decode("utf-8", errors="strict")
        .splitlines()
        if item
    )
    if tags != (G2_ADJOINT_AUTHORIZATION_TAG_NAME,):
        raise RuntimeError("Gate 8B authorization tag set at HEAD drifted")
    if manifest.target_commit != target_commit:
        raise RuntimeError("Gate 8B authorization manifest target drifted")
    observed_status = _authorization_git_status(repository_root).excluding(request.owned_paths)
    if observed_status.entries:
        raise RuntimeError("Gate 8B authorization Git status is not empty")
    for source in manifest.source_closure:
        actual = repository_root.joinpath(*PurePosixPath(source.path).parts)
        if actual.is_symlink() or not actual.is_file() or sha256_file(actual) != source.sha256:
            raise RuntimeError("Gate 8B authorization source closure drifted")
    final_status = _authorization_git_status(repository_root).excluding(request.owned_paths)
    if final_status.entries:
        raise RuntimeError("Gate 8B authorization Git status changed during observation")
    final_head = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", "--verify", "HEAD^{commit}")),
        "final authorization target commit",
    )
    final_tag_object = _strict_ascii_line(
        _raw_git(
            repository_root,
            ("show-ref", "--verify", "--hash", G2_ADJOINT_AUTHORIZATION_REF),
        ),
        "final authorization tag object ID",
    )
    final_tags = tuple(
        item
        for item in _raw_git(repository_root, ("tag", "--points-at", "HEAD"))
        .decode("utf-8", errors="strict")
        .splitlines()
        if item
    )
    if (
        final_head != target_commit
        or final_tag_object != tag_object_id
        or final_tags != (G2_ADJOINT_AUTHORIZATION_TAG_NAME,)
    ):
        raise RuntimeError("Gate 8B authorization identity changed during observation")
    observation = G2AdjointAuthorizationObservation.from_raw_tag(identity)
    return G2AdjointAuthorizationEvidence(raw_tag=identity, observation=observation)


def observe_g2_adjoint_production_authorization(
    request: _G2AdjointProductionObservationRequest,
) -> G2AdjointAuthorizationEvidence:
    evidence = observe_g2_adjoint_external_authorization(
        _G2AdjointAuthorizationObservationRequest(
            repository_root=request.repository_root,
            owned_paths=request.owned_paths,
        )
    )
    require_frozen_g2_adjoint_runtime_environment()
    process = observed_g2_adjoint_process()
    expected_command = G2AdjointAuthorizationProductionCommand(
        working_directory=request.repository_root.resolve(strict=True).as_posix(),
        operator_launcher=G2_ADJOINT_PRODUCTION_COMMAND,
        python_executable=process.python_executable,
        argv_suffix=process.process_argv[1:],
        orig_argv_suffix=process.original_argv[1:],
        module="ns_persistence.experiments.g2_adjoint_manifold",
        output_path=G2_ADJOINT_CHECKPOINT_DIRECTORY,
    )
    expected_runtime = G2AdjointAuthorizationRuntimeLocks(
        python_version=platform.python_version(),
        numpy_version=np.__version__,
        pydantic_version=pydantic.__version__,
        project_version=version("ns-persistence"),
        numerical_thread_environment=_frozen_environment()[3:7],
        virtual_environment=G2_ADJOINT_VIRTUAL_ENV,
        uv_cache_directory=G2_ADJOINT_UV_CACHE_DIRECTORY,
        uv_executable=G2_ADJOINT_UV_EXECUTABLE,
        uv_run_recursion_depth=G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
        python_dont_write_bytecode="1",
        python_pycache_prefix=G2_ADJOINT_PYCACHE_PREFIX,
        requested_worker_count=1,
        effective_worker_count=1,
        platform_identifier=platform.platform(),
        machine_identifier=platform.machine(),
        git_object_format="sha1",
    )
    require_frozen_g2_adjoint_invocation(request.output_directory, process)
    manifest = evidence.raw_tag.manifest
    if (
        manifest.production_command != expected_command
        or manifest.runtime_locks != expected_runtime
    ):
        raise RuntimeError("Gate 8B authorization runtime or invocation manifest drifted")
    return evidence


def _git_output(arguments: tuple[NonblankText, ...]) -> CommandOutput:
    completed = subprocess.run(
        ("git", *arguments),
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def _git_status() -> G2AdjointGitStatusSnapshot:
    completed = subprocess.run(
        ("git", "status", "--porcelain=v1", "-z", "--untracked-files=all"),
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
    )
    payload = completed.stdout.decode("utf-8", errors="surrogateescape")
    return G2AdjointGitStatusSnapshot.from_porcelain_v1_z(payload)


def _regular_file_digest(path: ArtifactPath) -> G2AdjointFileDigest:
    actual = PROJECT_ROOT.joinpath(*PurePosixPath(path).parts)
    if actual.is_symlink() or not actual.is_file():
        raise FileNotFoundError(f"Gate 8B source dependency is not a regular file: {actual}")
    return G2AdjointFileDigest(path=path, sha256=sha256_file(actual))


def require_g2_adjoint_production_authorization(
    request: _G2AdjointProductionObservationRequest,
) -> G2AdjointAuthorizationEvidence:
    return observe_g2_adjoint_production_authorization(request)


def require_g2_adjoint_authorization_ref_installed(
    repository_root: EvidenceDirectory,
) -> GatePassedFlag:
    git_entry = repository_root / ".git"
    common_directory: Path | None = None
    try:
        if git_entry.is_dir() and not git_entry.is_symlink():
            git_directory = git_entry
        elif git_entry.is_file() and not git_entry.is_symlink():
            pointer = git_entry.read_text(encoding="ascii").strip()
            if not pointer.startswith("gitdir: ") or "\n" in pointer:
                raise ValueError("malformed Git directory pointer")
            git_directory = Path(pointer.removeprefix("gitdir: "))
            if not git_directory.is_absolute():
                git_directory = repository_root / git_directory
        else:
            raise ValueError("missing Git directory")
        common_pointer = git_directory / "commondir"
        if common_pointer.is_file() and not common_pointer.is_symlink():
            common_value = common_pointer.read_text(encoding="ascii").strip()
            if not common_value or "\n" in common_value:
                raise ValueError("malformed Git common-directory pointer")
            common_directory = Path(common_value)
            if not common_directory.is_absolute():
                common_directory = git_directory / common_directory
        else:
            common_directory = git_directory
    except (OSError, UnicodeError, ValueError):
        common_directory = None
    if common_directory is None:
        raise RuntimeError("Gate 8B v2 production authorization ref is not installed")
    loose_ref = common_directory.joinpath(*PurePosixPath(G2_ADJOINT_AUTHORIZATION_REF).parts)
    if loose_ref.exists() or loose_ref.is_symlink():
        return True
    packed_refs = common_directory / "packed-refs"
    try:
        packed_lines = packed_refs.read_bytes().splitlines()
    except OSError:
        packed_lines = []
    expected_ref = G2_ADJOINT_AUTHORIZATION_REF.encode("ascii")
    if any(
        not line.startswith((b"#", b"^"))
        and len(parts := line.split(b" ", maxsplit=1)) == 2
        and parts[1] == expected_ref
        for line in packed_lines
    ):
        return True
    raise RuntimeError("Gate 8B v2 production authorization ref is not installed")


def _path_has_symlink_component(path: EvidenceDirectory) -> GatePassedFlag:
    absolute = path.absolute()
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current = current / part
        if current.is_symlink():
            return True
    return False


def require_g2_adjoint_staging_directory(
    staging_directory: EvidenceDirectory,
) -> GatePassedFlag:
    repository_root = PROJECT_ROOT.resolve(strict=True)
    absolute = staging_directory.absolute()
    if (
        PROJECT_ROOT.absolute() != repository_root
        or _path_has_symlink_component(staging_directory)
        or not staging_directory.is_dir()
        or staging_directory.is_symlink()
        or absolute.parent != repository_root
        or staging_directory.resolve(strict=True) != absolute
        or not staging_directory.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
        or staging_directory.name == G2_ADJOINT_STAGING_DIRECTORY_PREFIX
    ):
        raise RuntimeError("Gate 8B staging directory identity or containment drifted")
    return True


def require_exact_g2_adjoint_staging_entries(
    staging_directory: EvidenceDirectory,
    report_written: GatePassedFlag,
) -> GatePassedFlag:
    require_g2_adjoint_staging_directory(staging_directory)
    expected = tuple(
        sorted(
            (
                G2_ADJOINT_CONFIG_FILENAME,
                G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
                G2_ADJOINT_LEDGER_FILENAME,
                G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
                *((G2_ADJOINT_REPORT_FILENAME,) if report_written else ()),
            )
        )
    )
    entries = tuple(sorted(staging_directory.iterdir(), key=lambda item: item.name))
    if tuple(item.name for item in entries) != expected or any(
        item.is_symlink() or not item.is_file() for item in entries
    ):
        raise RuntimeError("Gate 8B staging entries or file identities drifted")
    return True


def require_g2_adjoint_canonical_path_parents(
    output_directory: EvidenceDirectory,
    marker_path: EvidenceDirectory,
) -> GatePassedFlag:
    repository_root = PROJECT_ROOT.resolve(strict=True)
    expected_output = repository_root.joinpath(*CANONICAL_CHECKPOINT.parts)
    actual_output = (
        output_directory.absolute()
        if output_directory.is_absolute()
        else repository_root.joinpath(*output_directory.parts)
    )
    expected_marker = repository_root.joinpath(*ATTEMPT_MARKER_PATH.parts)
    if (
        PROJECT_ROOT.absolute() != repository_root
        or actual_output != expected_output
        or marker_path.absolute() != expected_marker
        or _path_has_symlink_component(actual_output.parent)
        or _path_has_symlink_component(marker_path.parent)
        or not actual_output.parent.is_dir()
        or not marker_path.parent.is_dir()
    ):
        raise RuntimeError("Gate 8B canonical artifact parent identity drifted")
    return True


def create_g2_adjoint_staging_directory() -> EvidenceDirectory:
    staging = Path(
        mkdtemp(
            prefix=G2_ADJOINT_STAGING_DIRECTORY_PREFIX,
            dir=PROJECT_ROOT,
        )
    )
    require_g2_adjoint_staging_directory(staging)
    return staging


def cleanup_g2_adjoint_staging_directory(
    staging_directory: EvidenceDirectory,
) -> None:
    require_g2_adjoint_staging_directory(staging_directory)
    shutil.rmtree(staging_directory)


def capture_g2_adjoint_source_snapshot(
    source_paths: tuple[ArtifactPath, ...],
) -> G2AdjointSourceSnapshot:
    if source_paths != G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS:
        raise ValueError("Gate 8B source path sequence drifted")
    return G2AdjointSourceSnapshot(
        git_revision=_git_output(("rev-parse", "HEAD")).strip(),
        branch_or_detached=_git_output(("rev-parse", "--abbrev-ref", "HEAD")).strip(),
        tags=tuple(sorted(filter(None, _git_output(("tag", "--points-at", "HEAD")).splitlines()))),
        git_status=_git_status(),
        source_closure=tuple(_regular_file_digest(path) for path in source_paths),
    )


def require_g2_adjoint_source_locks(
    snapshot: G2AdjointSourceSnapshot,
) -> GatePassedFlag:
    authority = G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    if authority is None:
        raise RuntimeError("Gate 8B v2 final-literal authority is not compiled")
    closure = {item.path: item.sha256 for item in snapshot.source_closure}
    required = (
        *((path, digest) for _, path, digest in G2_ADJOINT_PRIMARY_SOURCE_LOCKS),
        *G2_ADJOINT_PREREGISTRATION_LOCKS,
        (
            authority.path,
            authority.amendment_sha256,
        ),
        *G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS,
    )
    if any(closure.get(path) != digest for path, digest in required):
        raise RuntimeError("Gate 8B immutable source lock failed before numerical execution")
    return True


def _observe_g2_adjoint_authorization_candidate_commit() -> GitRevision:
    repository_root = PROJECT_ROOT.resolve(strict=True)
    if (
        PROJECT_ROOT.absolute() != repository_root
        or repository_root.as_posix() != G2_ADJOINT_PRODUCTION_ROOT
        or Path.cwd().resolve(strict=True) != repository_root
    ):
        raise RuntimeError("Gate 8B authorization renderer repository identity drifted")
    _require_safe_git_repository(repository_root)
    git_top_level = Path(
        _strict_ascii_line(
            _raw_git(
                repository_root,
                ("rev-parse", "--path-format=absolute", "--show-toplevel"),
            ),
            "authorization renderer Git top level",
        )
    )
    if git_top_level != repository_root:
        raise RuntimeError("Gate 8B authorization renderer Git top level drifted")
    _require_authorization_artifact_absence(
        _G2AdjointAuthorizationObservationRequest(repository_root=repository_root)
    )
    object_format = _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", "--show-object-format")),
        "authorization renderer Git object format",
    )
    if object_format != "sha1":
        raise RuntimeError("Gate 8B authorization renderer Git object format is not sha1")
    symbolic_head = _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=("symbolic-ref", "-q", "HEAD"),
            accepted_return_codes=(0, 1),
        )
    )
    if symbolic_head.return_code == 0 or symbolic_head.stdout:
        raise RuntimeError("Gate 8B authorization renderer requires detached HEAD")
    canonical_ref = _run_raw_git(
        _GitCommandRequest(
            repository_root=repository_root,
            arguments=("show-ref", "--verify", "--quiet", G2_ADJOINT_AUTHORIZATION_REF),
            accepted_return_codes=(0, 1),
        )
    )
    if canonical_ref.return_code != 1 or canonical_ref.stdout or canonical_ref.stderr:
        raise RuntimeError("Gate 8B authorization renderer requires the canonical ref absent")
    if _raw_git(repository_root, ("tag", "--points-at", "HEAD")):
        raise RuntimeError("Gate 8B authorization renderer requires no tag at HEAD")
    if _authorization_git_status(repository_root).entries:
        raise RuntimeError("Gate 8B authorization renderer requires an empty Git status")
    return _strict_ascii_line(
        _raw_git(repository_root, ("rev-parse", "--verify", "HEAD^{commit}")),
        "authorization renderer target commit",
    )


def require_unchanged_g2_adjoint_source_state(
    recorded: G2AdjointSourceSnapshot,
    current: G2AdjointSourceSnapshot,
    recorded_owned_paths: tuple[ArtifactPath, ...],
    current_owned_paths: tuple[ArtifactPath, ...] | None = None,
) -> GatePassedFlag:
    recorded_revision = (
        recorded.git_revision,
        recorded.branch_or_detached,
        recorded.tags,
        recorded.source_closure,
    )
    current_revision = (
        current.git_revision,
        current.branch_or_detached,
        current.tags,
        current.source_closure,
    )
    live_exclusions = recorded_owned_paths if current_owned_paths is None else current_owned_paths
    if current_revision != recorded_revision or current.git_status.excluding(
        live_exclusions
    ) != recorded.git_status.excluding(recorded_owned_paths):
        raise RuntimeError("source checkout changed during Gate 8B execution")
    return True


def _frozen_environment() -> tuple[
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
]:
    return (
        G2AdjointEnvironmentValue(name="VIRTUAL_ENV", value=G2_ADJOINT_VIRTUAL_ENV),
        G2AdjointEnvironmentValue(name="UV_CACHE_DIR", value=G2_ADJOINT_UV_CACHE_DIRECTORY),
        G2AdjointEnvironmentValue(name="UV", value=G2_ADJOINT_UV_EXECUTABLE),
        G2AdjointEnvironmentValue(name="OPENBLAS_NUM_THREADS", value="1"),
        G2AdjointEnvironmentValue(name="OMP_NUM_THREADS", value="1"),
        G2AdjointEnvironmentValue(name="MKL_NUM_THREADS", value="1"),
        G2AdjointEnvironmentValue(name="NUMEXPR_NUM_THREADS", value="1"),
        G2AdjointEnvironmentValue(name="PYTHONDONTWRITEBYTECODE", value="1"),
        G2AdjointEnvironmentValue(name="PYTHONPYCACHEPREFIX", value=G2_ADJOINT_PYCACHE_PREFIX),
    )


def _observed_attempt_environment() -> tuple[
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
    G2AdjointEnvironmentValue,
]:
    observed = tuple(
        G2AdjointEnvironmentValue(
            name=item.name,
            value=os.environ[item.name] if item.name in os.environ else None,
        )
        for item in _frozen_environment()
    )
    return (
        observed[0],
        observed[1],
        observed[2],
        observed[3],
        observed[4],
        observed[5],
        observed[6],
        observed[7],
        observed[8],
    )


def require_frozen_g2_adjoint_runtime_environment() -> GatePassedFlag:
    frozen_values = tuple("1" for _ in NUMERICAL_THREAD_ENVIRONMENT)
    live_values = tuple(os.environ.get(name) for name in NUMERICAL_THREAD_ENVIRONMENT)
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != frozen_values
        or live_values != frozen_values
        or os.environ.get("VIRTUAL_ENV") != G2_ADJOINT_VIRTUAL_ENV
        or os.environ.get("UV_CACHE_DIR") != G2_ADJOINT_UV_CACHE_DIRECTORY
        or os.environ.get("UV") != G2_ADJOINT_UV_EXECUTABLE
        or os.environ.get("UV_RUN_RECURSION_DEPTH") != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
        or os.environ.get("PYTHONDONTWRITEBYTECODE") != "1"
        or os.environ.get("PYTHONPYCACHEPREFIX") != G2_ADJOINT_PYCACHE_PREFIX
        or PYCACHE_PREFIX.exists()
        or PYCACHE_PREFIX.is_symlink()
    ):
        raise RuntimeError("Gate 8B production runtime environment is not frozen")
    return True


def observed_g2_adjoint_process() -> G2AdjointProcessEvidence:
    uv_executable = os.environ["UV"] if "UV" in os.environ else None
    recursion_depth = (
        os.environ["UV_RUN_RECURSION_DEPTH"] if "UV_RUN_RECURSION_DEPTH" in os.environ else None
    )
    return G2AdjointProcessEvidence(
        working_directory=Path.cwd().resolve().as_posix(),
        python_executable=sys.executable,
        original_argv=tuple(sys.orig_argv),
        process_argv=tuple(sys.argv),
        uv_executable=uv_executable,
        uv_run_recursion_depth=recursion_depth,
    )


def require_frozen_g2_adjoint_invocation(
    output_directory: EvidenceDirectory,
    process: G2AdjointProcessEvidence,
) -> GatePassedFlag:
    expected_arguments = ("--output-directory", G2_ADJOINT_CHECKPOINT_DIRECTORY)
    expected_original = (
        "-m",
        "ns_persistence.experiments.g2_adjoint_manifold",
        *expected_arguments,
    )
    if (
        output_directory != CANONICAL_CHECKPOINT
        or PROJECT_ROOT.resolve().as_posix() != G2_ADJOINT_PRODUCTION_ROOT
        or process.working_directory != PROJECT_ROOT.resolve().as_posix()
        or process.python_executable != G2_ADJOINT_PYTHON_EXECUTABLE
        or process.original_argv[1:] != expected_original
        or process.process_argv[1:] != expected_arguments
        or Path(process.original_argv[0]).resolve() != Path(process.python_executable).resolve()
        or process.uv_executable != G2_ADJOINT_UV_EXECUTABLE
        or process.uv_run_recursion_depth != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
    ):
        raise RuntimeError("Gate 8B production invocation is not frozen")
    return True


def require_frozen_g2_adjoint_replay_invocation(
    checkpoint_directory: EvidenceDirectory,
    process: G2AdjointProcessEvidence,
) -> GatePassedFlag:
    expected_arguments = ("--replay-checkpoint", G2_ADJOINT_CHECKPOINT_DIRECTORY)
    expected_original = (
        "-m",
        "ns_persistence.experiments.g2_adjoint_manifold",
        *expected_arguments,
    )
    if (
        checkpoint_directory != CANONICAL_CHECKPOINT
        or PROJECT_ROOT.resolve().as_posix() != G2_ADJOINT_PRODUCTION_ROOT
        or process.working_directory != PROJECT_ROOT.resolve().as_posix()
        or process.python_executable != G2_ADJOINT_PYTHON_EXECUTABLE
        or process.original_argv[1:] != expected_original
        or process.process_argv[1:] != expected_arguments
        or Path(process.original_argv[0]).resolve() != Path(process.python_executable).resolve()
        or process.uv_executable != G2_ADJOINT_UV_EXECUTABLE
        or process.uv_run_recursion_depth != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
    ):
        raise RuntimeError("Gate 8B public replay invocation is not frozen")
    return True


def _write_text_file(path: EvidenceDirectory, content: NonblankText) -> None:
    with path.open("x", encoding="utf-8") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())


def create_g2_adjoint_attempt_marker(
    path: EvidenceDirectory,
    started_at: AwareTimestamp,
    process: G2AdjointProcessEvidence,
) -> G2AdjointAttemptMarker:
    marker = G2AdjointAttemptMarker(
        schema_version="g2-adjoint-manifold-attempt-v2",
        run_id=G2_ADJOINT_RUN_ID,
        checkpoint_artifact_directory=G2_ADJOINT_CHECKPOINT_DIRECTORY,
        started_at=started_at,
        process=process,
        environment=_observed_attempt_environment(),
    )
    if not all(hasattr(os, name) for name in ("O_NOFOLLOW", "O_DIRECTORY", "O_CLOEXEC")):
        raise RuntimeError("Gate 8B no-follow marker creation is unavailable")
    absolute = path.absolute()
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    directory_descriptors: list[int] = []
    marker_descriptor: int | None = None
    reload_descriptor: int | None = None
    try:
        parent_descriptor = os.open(absolute.anchor, directory_flags)
        directory_descriptors.append(parent_descriptor)
        for component in absolute.parent.parts[1:]:
            parent_descriptor = os.open(
                component,
                directory_flags,
                dir_fd=parent_descriptor,
            )
            directory_descriptors.append(parent_descriptor)
        marker_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
        try:
            marker_descriptor = os.open(
                absolute.name,
                marker_flags,
                0o600,
                dir_fd=parent_descriptor,
            )
        except FileExistsError as error:
            raise FileExistsError(f"Gate 8B attempt marker already exists: {path}") from error
        payload = (marker.model_dump_json(indent=2) + "\n").encode("utf-8")
        remaining = memoryview(payload)
        while remaining:
            written = os.write(marker_descriptor, remaining)
            if written <= 0:
                raise OSError("Gate 8B attempt marker write made no progress")
            remaining = remaining[written:]
        os.fsync(marker_descriptor)
        os.fsync(parent_descriptor)
        reload_descriptor = os.open(
            absolute.name,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=parent_descriptor,
        )
        written_identity = os.fstat(marker_descriptor)
        reload_identity = os.fstat(reload_descriptor)
        if (written_identity.st_dev, written_identity.st_ino) != (
            reload_identity.st_dev,
            reload_identity.st_ino,
        ):
            raise RuntimeError("Gate 8B attempt marker identity changed during strict reload")
        reloaded_bytes = bytearray()
        while chunk := os.read(reload_descriptor, HASH_CHUNK_SIZE):
            reloaded_bytes.extend(chunk)
        reloaded = G2AdjointAttemptMarker.model_validate_json(reloaded_bytes, strict=True)
        if reloaded != marker:
            raise RuntimeError("strict Gate 8B attempt-marker reload changed the marker")
        return reloaded
    finally:
        if reload_descriptor is not None:
            os.close(reload_descriptor)
        if marker_descriptor is not None:
            os.close(marker_descriptor)
        for descriptor in reversed(directory_descriptors):
            os.close(descriptor)


def render_g2_adjoint_ledger(document: G2AdjointLedgerDocument) -> NonblankText:
    lines: list[NonblankText] = [
        f"# {document.schema_version}",
        "",
        "| row_id | value | margin |",
        "|---|---:|---:|",
    ]
    for row in document.rows:
        margin = "null" if row.margin is None else f"{row.margin:.17g}"
        lines.append(f"| {row.row_id} | {row.value} | {margin} |")
    lines.extend(
        (
            "",
            "| run_id | rung | initial_enstrophy | final_time | viscosity | grid_size | "
            "time_step | dealias_convention | optimizer | iterations | wall_time | "
            "terminal_enstrophy | normalized_terminal_enstrophy | status |",
            "|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---|",
        )
    )
    for run_row in document.run_rows:
        values = (
            run_row.run_id,
            run_row.rung,
            f"{run_row.initial_enstrophy:.17g}",
            f"{run_row.final_time:.17g}",
            f"{run_row.viscosity:.17g}",
            str(run_row.grid_size),
            f"{run_row.time_step:.17g}",
            run_row.dealias_convention.value,
            run_row.optimizer,
            str(run_row.iterations),
            f"{run_row.wall_time:.17g}",
            f"{run_row.terminal_enstrophy:.17g}",
            f"{run_row.normalized_terminal_enstrophy:.17g}",
            run_row.status.value,
        )
        lines.append(f"| {' | '.join(values)} |")
    return "\n".join(lines) + "\n"


def build_g2_adjoint_verdict(
    evidence: G2AdjointScientificEvidence,
) -> G2AdjointGateVerdict:
    pairings = {
        kind: tuple(item for item in evidence.pairings if item.kind is kind)
        for kind in G2AdjointPairingKind
    }
    differences = {
        kind: tuple(item for item in evidence.finite_differences if item.kind is kind)
        for kind in G2AdjointFiniteDifferenceKind
    }
    field_identities = {
        kind: tuple(item for item in evidence.field_identities if item.kind is kind)
        for kind in G2AdjointFieldIdentityKind
    }
    objective_differences = tuple(
        item
        for item in evidence.finite_differences
        if item.kind is not G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE
    )
    nonlinear_nonvacuity = (
        all(
            item.nonvacuity_margin is not None and item.nonvacuity_margin > 0.0
            for item in objective_differences
        )
        and all(item.passed for item in evidence.projected_gradient_nonvacuities)
        and all(
            isinstance(item, G2AdjointAvailableProjectedGradient)
            for item in evidence.projected_gradient_availabilities
        )
    )
    numerical_margins = all(
        item.margin is not None and item.margin > 0.0 and item.value == "true"
        for item in evidence.mandatory_gate_projections()
    )
    components = (
        all(item.passed for item in evidence.structures),
        evidence.gram_separation.passed,
        all(item.passed for item in pairings[G2AdjointPairingKind.NONLINEAR_TRANSPOSE]),
        all(item.passed for item in differences[G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE]),
        all(item.passed for item in pairings[G2AdjointPairingKind.ONE_STEP_TRANSPOSE]),
        all(item.passed for item in pairings[G2AdjointPairingKind.TRAJECTORY_TRANSPOSE]),
        all(item.passed for item in pairings[G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE]),
        all(item.passed for item in field_identities[G2AdjointFieldIdentityKind.UNIT_SHEAR_ADJOINT])
        and all(
            item.passed
            for item in evidence.exact_targets
            if item.kind is G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT
        ),
        all(
            item.passed
            for item in differences[G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE]
        ),
        all(item.passed for item in evidence.retractions),
        all(item.passed for item in evidence.tangencies),
        all(item.passed for item in evidence.riesz_identities),
        all(
            item.passed for item in field_identities[G2AdjointFieldIdentityKind.TANGENT_PROJECTION]
        ),
        all(
            item.passed
            for kind in (
                G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION,
                G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION,
            )
            for item in differences[kind]
        ),
        all(item.passed for item in evidence.analytic_zero_controls)
        and all(item.passed for item in evidence.categorical_coefficients),
        nonlinear_nonvacuity,
        numerical_margins,
    )
    return G2AdjointGateVerdict(
        source_locks=True,
        gate8a_fixture_replay=True,
        structural_invariants=components[0],
        gram_separation=components[1],
        nonlinear_transpose=components[2],
        nonlinear_scalar_finite_difference=components[3],
        one_step_transpose=components[4],
        trajectory_transpose=components[5],
        terminal_enstrophy_transpose=components[6],
        unit_shear_exact=components[7],
        unconstrained_finite_difference=components[8],
        retraction=components[9],
        tangency=components[10],
        h1_riesz=components[11],
        h1_projection=components[12],
        manifold_finite_difference=components[13],
        analytic_zero_controls=components[14],
        nonlinear_nonvacuity=components[15],
        trajectory_digests=True,
        numerical_gate_margins=components[16],
        archive_links_complete=True,
        passed=all(components),
    )


def build_g2_adjoint_ledger(
    config: G2AdjointConfig,
    evidence: G2AdjointScientificEvidence,
    verdict: G2AdjointGateVerdict,
    status: G2AdjointRunStatus,
    wall_times: tuple[
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
    ],
) -> G2AdjointLedgerDocument:
    verdict_rows = tuple(
        G2AdjointLedgerRow(
            row_id=f"verdict:{name}",
            value="true" if value else "false",
            margin=None,
        )
        for name, value in verdict
    )
    rows = (
        *evidence.gate_projections(),
        *verdict_rows,
        G2AdjointLedgerRow(row_id="report:status", value=status.value, margin=None),
    )
    terminal_by_run = {item.schedule_run_id: item for item in evidence.terminal_enstrophies}
    integration_by_run = {item.run_id: item for item in config.integrations}
    wall_by_run = {item.schedule_run_id: item.wall_time for item in wall_times}
    run_rows = tuple(
        G2AdjointRunLedgerRow(
            run_id=run_id,
            rung="G2-Gate8B",
            initial_enstrophy=terminal_by_run[run_id].initial_enstrophy,
            final_time=integration_by_run[run_id].final_time,
            viscosity=integration_by_run[run_id].viscosity,
            grid_size=integration_by_run[run_id].grid_size,
            time_step=integration_by_run[run_id].time_step,
            dealias_convention=config.dealias_convention,
            optimizer="none",
            iterations=0,
            wall_time=wall_by_run[run_id],
            terminal_enstrophy=terminal_by_run[run_id].terminal_enstrophy,
            normalized_terminal_enstrophy=(
                terminal_by_run[run_id].terminal_enstrophy
                / terminal_by_run[run_id].initial_enstrophy ** 1.5
            ),
            status=status,
        )
        for run_id, _, _ in G2_ADJOINT_SCHEDULES
    )
    return G2AdjointLedgerDocument(
        schema_version="g2-adjoint-manifold-ledger-v2",
        rows=rows,
        run_rows=(run_rows[0], run_rows[1], run_rows[2]),
        status=status,
    )


def build_g2_adjoint_scope() -> G2AdjointScope:
    return G2AdjointScope(
        claim=(
            "For the frozen Gate 8B fixtures and schedule, the implemented reverse-stage "
            "map is the real-inner-product transpose of the implemented strict-dealiased "
            "fixed-step IFRK4 tangent; its terminal-enstrophy covector gives the same "
            "directional derivative as the Gate 8A tangent and independent centered finite "
            "differences; and the implemented H1 Riesz projection gives the derivative of "
            "the terminal objective on the frozen fixed-enstrophy manifold arcs."
        ),
        evidence_level="E2",
        clay_door="none",
        classification="calibration",
        equation="unforced 3D incompressible Navier-Stokes",
        domain="periodic unit cube [0,1)^3",
        discrete_map="strict-dealiased fixed-step IFRK4",
        adjoint_limited_to_frozen_map=True,
        optimizer_certified=False,
        stationary_point_certified=False,
        scaling_reproduced=False,
        continuum_theorem_proved=False,
        clay_problem_solved=False,
    )


def build_g2_adjoint_source_locks() -> tuple[G2AdjointSourceLock, G2AdjointSourceLock]:
    locks = tuple(
        G2AdjointSourceLock(source_id=source_id, path=path, sha256=digest)
        for source_id, path, digest in G2_ADJOINT_PRIMARY_SOURCE_LOCKS
    )
    return locks[0], locks[1]


def g2_adjoint_trajectory_digests(
    graph: G2AdjointNumericalGraph,
) -> tuple[
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryDigest,
    G2AdjointTrajectoryDigest,
]:
    digests = tuple(
        digest
        for schedule in graph.schedules
        for digest in (
            schedule.arbitrary_reverse.digest,
            schedule.objective_reverse.digest,
        )
    )
    return digests[0], digests[1], digests[2], digests[3], digests[4], digests[5]


def _support_artifact(
    role: G2AdjointSupportRole,
    canonical_path: ArtifactPath,
    actual_path: EvidenceDirectory,
) -> G2AdjointSupportArtifact:
    if actual_path.is_symlink() or not actual_path.is_file():
        raise FileNotFoundError(f"Gate 8B support artifact is not a regular file: {actual_path}")
    return G2AdjointSupportArtifact(
        role=role,
        path=canonical_path,
        sha256=sha256_file(actual_path),
    )


def build_g2_adjoint_support_artifacts(
    staging_directory: EvidenceDirectory,
    marker_path: EvidenceDirectory,
) -> tuple[
    G2AdjointSupportArtifact,
    G2AdjointSupportArtifact,
    G2AdjointSupportArtifact,
    G2AdjointSupportArtifact,
    G2AdjointSupportArtifact,
]:
    checkpoint = G2_ADJOINT_CHECKPOINT_DIRECTORY
    artifacts = (
        _support_artifact("attempt_marker", G2_ADJOINT_ATTEMPT_MARKER_PATH, marker_path),
        _support_artifact(
            "config",
            f"{checkpoint}/{G2_ADJOINT_CONFIG_FILENAME}",
            staging_directory / G2_ADJOINT_CONFIG_FILENAME,
        ),
        _support_artifact(
            "fixtures",
            f"{checkpoint}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
            staging_directory / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        ),
        _support_artifact(
            "results",
            f"{checkpoint}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
            staging_directory / G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        ),
        _support_artifact(
            "ledger",
            f"{checkpoint}/{G2_ADJOINT_LEDGER_FILENAME}",
            staging_directory / G2_ADJOINT_LEDGER_FILENAME,
        ),
    )
    return artifacts


def build_g2_adjoint_report(assembly: _ReportAssembly) -> G2AdjointReport:
    verdict = build_g2_adjoint_verdict(assembly.evidence)
    status = G2AdjointRunStatus.PASSED if verdict.passed else G2AdjointRunStatus.FAILED
    ledger = build_g2_adjoint_ledger(
        assembly.config,
        assembly.evidence,
        verdict,
        status,
        assembly.wall_times,
    )
    provenance = G2AdjointProvenance(
        checkpoint_run_id=G2_ADJOINT_RUN_ID,
        checkpoint_artifact_directory=G2_ADJOINT_CHECKPOINT_DIRECTORY,
        timestamp=assembly.marker.started_at,
        authorization_preflight=assembly.authorization_preflight,
        authorization_prepublication=assembly.authorization_prepublication,
        preflight_snapshot=assembly.preflight,
        prepublication_snapshot=assembly.prepublication,
        final_snapshot=assembly.final_snapshot,
        staging_artifact_directory=assembly.staging,
        python_version=platform.python_version(),
        numpy_version=np.__version__,
        pydantic_version=pydantic.__version__,
        project_version=version("ns-persistence"),
        requested_worker_count=1,
        worker_count=1,
        replay_command=G2_ADJOINT_REPLAY_COMMAND,
        process=assembly.process,
        environment=_frozen_environment(),
        schedule_wall_times=assembly.wall_times,
        artifacts=assembly.artifacts,
    )
    payload = G2AdjointPayload(
        scope=build_g2_adjoint_scope(),
        config=assembly.config,
        attempt_marker=assembly.marker,
        sources=build_g2_adjoint_source_locks(),
        gate8a_fixture_dependency=assembly.gate8a_dependency,
        archives=assembly.archives,
        evidence=assembly.evidence,
        trajectory_digests=assembly.trajectory_digests,
        verdict=verdict,
        status=status,
        ledger=ledger,
        provenance=provenance,
    )
    return G2AdjointReport(
        schema_version="g2-adjoint-manifold-report-v2",
        status=status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )


def write_g2_adjoint_metadata(
    staging_directory: EvidenceDirectory,
    config: G2AdjointConfig,
    ledger: G2AdjointLedgerDocument,
) -> None:
    _write_text_file(
        staging_directory / G2_ADJOINT_CONFIG_FILENAME,
        config.model_dump_json(indent=2) + "\n",
    )
    _write_text_file(
        staging_directory / G2_ADJOINT_LEDGER_FILENAME,
        render_g2_adjoint_ledger(ledger),
    )


def write_g2_adjoint_report(
    staging_directory: EvidenceDirectory,
    report: G2AdjointReport,
) -> None:
    _write_text_file(
        staging_directory / G2_ADJOINT_REPORT_FILENAME,
        report.model_dump_json(indent=2) + "\n",
    )


def require_frozen_g2_adjoint_replay_environment(
    provenance: G2AdjointProvenance,
) -> GatePassedFlag:
    require_frozen_g2_adjoint_runtime_environment()
    live_versions = (
        platform.python_version(),
        np.__version__,
        pydantic.__version__,
        version("ns-persistence"),
    )
    recorded_versions = (
        provenance.python_version,
        provenance.numpy_version,
        provenance.pydantic_version,
        provenance.project_version,
    )
    if live_versions != recorded_versions:
        raise RuntimeError("Gate 8B replay numerical stack version drifted")
    return True


def _require_g2_adjoint_support_artifact(
    artifact: G2AdjointSupportArtifact,
    actual_path: EvidenceDirectory,
) -> GatePassedFlag:
    expected = _support_artifact(artifact.role, artifact.path, actual_path)
    if expected != artifact:
        raise RuntimeError("Gate 8B replay support artifact digest drifted")
    return True


def _actual_g2_adjoint_replay_owned_paths(
    checkpoint_directory: EvidenceDirectory,
    marker_path: EvidenceDirectory,
) -> tuple[ArtifactPath, ...]:
    root = PROJECT_ROOT.resolve(strict=True)
    expected_marker = root.joinpath(*ATTEMPT_MARKER_PATH.parts)
    if (
        marker_path.absolute() != expected_marker
        or _path_has_symlink_component(marker_path.parent)
        or not marker_path.parent.is_dir()
    ):
        raise RuntimeError("Gate 8B replay marker path identity drifted")
    owned: list[ArtifactPath] = [G2_ADJOINT_ATTEMPT_MARKER_PATH]
    checkpoint = checkpoint_directory.absolute()
    canonical_checkpoint = root.joinpath(*CANONICAL_CHECKPOINT.parts)
    if checkpoint == canonical_checkpoint:
        require_g2_adjoint_canonical_path_parents(checkpoint, marker_path)
        if (
            checkpoint.is_symlink()
            or not checkpoint.is_dir()
            or checkpoint.resolve(strict=True) != canonical_checkpoint
        ):
            raise RuntimeError("Gate 8B canonical checkpoint path identity drifted")
        owned.append(G2_ADJOINT_CHECKPOINT_DIRECTORY)
    elif (
        checkpoint.parent == root
        and checkpoint.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
        and checkpoint.name != G2_ADJOINT_STAGING_DIRECTORY_PREFIX
    ):
        require_g2_adjoint_staging_directory(checkpoint)
        owned.append(checkpoint.name)
    else:
        raise RuntimeError("Gate 8B replay checkpoint path identity drifted")
    return tuple(owned)


def _semantic_g2_adjoint_match(
    actual: object,
    recorded: object,
    relative_tolerance: float,
) -> GatePassedFlag:
    if isinstance(actual, float) and isinstance(recorded, float):
        return abs(actual - recorded) <= relative_tolerance * max(
            abs(actual),
            abs(recorded),
            1.0e-30,
        )
    if isinstance(actual, dict) and isinstance(recorded, dict):
        return actual.keys() == recorded.keys() and all(
            _semantic_g2_adjoint_match(
                actual[key],
                recorded[key],
                relative_tolerance,
            )
            for key in actual
        )
    if isinstance(actual, (list, tuple)) and isinstance(recorded, (list, tuple)):
        return len(actual) == len(recorded) and all(
            _semantic_g2_adjoint_match(
                actual_item,
                recorded_item,
                relative_tolerance,
            )
            for actual_item, recorded_item in zip(actual, recorded, strict=True)
        )
    return actual == recorded


def replay_g2_adjoint_report(
    checkpoint_directory: EvidenceDirectory,
    marker_path: EvidenceDirectory,
) -> G2AdjointReport:
    replay_owned_paths = _actual_g2_adjoint_replay_owned_paths(
        checkpoint_directory,
        marker_path,
    )
    config_path = checkpoint_directory / G2_ADJOINT_CONFIG_FILENAME
    fixture_path = checkpoint_directory / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME
    result_path = checkpoint_directory / G2_ADJOINT_RESULT_ARCHIVE_FILENAME
    ledger_path = checkpoint_directory / G2_ADJOINT_LEDGER_FILENAME
    report_path = checkpoint_directory / G2_ADJOINT_REPORT_FILENAME
    retained_paths = (
        marker_path,
        config_path,
        fixture_path,
        result_path,
        ledger_path,
        report_path,
    )
    if any(path.is_symlink() or not path.is_file() for path in retained_paths):
        raise RuntimeError("Gate 8B replay requires regular retained artifact files")
    root = PROJECT_ROOT.resolve(strict=True)
    canonical_checkpoint = root.joinpath(*CANONICAL_CHECKPOINT.parts)
    is_canonical_replay = checkpoint_directory.absolute() == canonical_checkpoint
    if is_canonical_replay:
        expected_entries = tuple(
            sorted(
                (
                    G2_ADJOINT_CONFIG_FILENAME,
                    G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
                    G2_ADJOINT_LEDGER_FILENAME,
                    G2_ADJOINT_REPORT_FILENAME,
                    G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
                )
            )
        )
        checkpoint_entries = tuple(
            sorted(checkpoint_directory.iterdir(), key=lambda item: item.name)
        )
        if tuple(item.name for item in checkpoint_entries) != expected_entries or any(
            item.is_symlink() or not item.is_file() for item in checkpoint_entries
        ):
            raise RuntimeError("Gate 8B canonical checkpoint entries drifted")
    else:
        require_exact_g2_adjoint_staging_entries(checkpoint_directory, True)
    marker = G2AdjointAttemptMarker.model_validate_json(marker_path.read_bytes(), strict=True)
    config = G2AdjointConfig.model_validate_json(config_path.read_bytes(), strict=True)
    report = G2AdjointReport.model_validate_json(report_path.read_bytes(), strict=True)
    ledger = report.payload.ledger
    if config != frozen_g2_adjoint_config() or report.payload.config != config:
        raise RuntimeError("Gate 8B replay configuration drifted")
    if report.payload.attempt_marker != marker:
        raise RuntimeError("Gate 8B replay attempt marker drifted")
    historical_staging = report.payload.provenance.staging_artifact_directory
    historical_staging_path = root / historical_staging
    if is_canonical_replay and (
        historical_staging_path.exists() or historical_staging_path.is_symlink()
    ):
        raise RuntimeError("Gate 8B historical staging path exists during canonical replay")
    replay_authorization = observe_g2_adjoint_external_authorization(
        _G2AdjointAuthorizationObservationRequest(
            repository_root=PROJECT_ROOT,
            owned_paths=replay_owned_paths,
        )
    )
    if replay_authorization.observation != report.payload.provenance.authorization_prepublication:
        raise RuntimeError("Gate 8B replay authorization observation drifted")
    _require_authorized_g2_adjoint_provenance(
        replay_authorization,
        report.payload.provenance,
    )
    require_frozen_g2_adjoint_replay_environment(report.payload.provenance)
    source_paths = tuple(
        item.path for item in report.payload.provenance.final_snapshot.source_closure
    )
    current_snapshot = capture_g2_adjoint_source_snapshot(source_paths)
    require_g2_adjoint_source_locks(current_snapshot)
    recorded_owned_paths = (
        (*replay_owned_paths, historical_staging) if is_canonical_replay else replay_owned_paths
    )
    require_unchanged_g2_adjoint_source_state(
        report.payload.provenance.final_snapshot,
        current_snapshot,
        recorded_owned_paths,
        replay_owned_paths,
    )
    artifact_paths = (
        marker_path,
        config_path,
        fixture_path,
        result_path,
        ledger_path,
    )
    for artifact, actual_path in zip(
        report.payload.provenance.artifacts,
        artifact_paths,
        strict=True,
    ):
        _require_g2_adjoint_support_artifact(artifact, actual_path)
    gate8a_dependency, _ = load_and_verify_gate8a_fixture_dependency(PROJECT_ROOT)
    if gate8a_dependency != report.payload.gate8a_fixture_dependency:
        raise RuntimeError("Gate 8B replay retained Gate 8A dependency drifted")
    recorded_fixtures = read_and_verify_g2_adjoint_archive(
        report.payload.archives[0],
        fixture_path,
    )
    recorded_results = read_and_verify_g2_adjoint_archive(
        report.payload.archives[1],
        result_path,
    )
    graph = build_g2_adjoint_numerical_graph(config)
    require_exact_g2_adjoint_members(recorded_fixtures, graph.fixture_members)
    require_exact_g2_adjoint_members(recorded_results, graph.result_members)
    replayed_evidence = build_g2_adjoint_scientific_evidence(graph)
    recorded_evidence = report.payload.evidence
    exact_construction_evidence = (
        replayed_evidence.probe == recorded_evidence.probe
        and replayed_evidence.projected_gradient_fields
        == recorded_evidence.projected_gradient_fields
        and replayed_evidence.projected_gradient_availabilities
        == recorded_evidence.projected_gradient_availabilities
        and replayed_evidence.raw_tangent_fields == recorded_evidence.raw_tangent_fields
        and replayed_evidence.normalized_directions == recorded_evidence.normalized_directions
    )
    if not exact_construction_evidence:
        raise RuntimeError("Gate 8B replay exact construction evidence drifted")
    if not _semantic_g2_adjoint_match(
        replayed_evidence.model_dump(),
        recorded_evidence.model_dump(),
        config.semantic_replay_relative_tolerance,
    ):
        raise RuntimeError("Gate 8B replay scientific evidence drifted")
    replayed_trajectories = g2_adjoint_trajectory_digests(graph)
    if replayed_trajectories != report.payload.trajectory_digests:
        raise RuntimeError("Gate 8B replay trajectory digests drifted")
    replayed_verdict = build_g2_adjoint_verdict(replayed_evidence)
    replayed_status = (
        G2AdjointRunStatus.PASSED if replayed_verdict.passed else G2AdjointRunStatus.FAILED
    )
    replayed_ledger = build_g2_adjoint_ledger(
        config,
        replayed_evidence,
        replayed_verdict,
        replayed_status,
        report.payload.provenance.schedule_wall_times,
    )
    _require_authorized_g2_adjoint_output_graph(
        replay_authorization,
        graph,
        replayed_evidence,
        replayed_ledger,
    )
    if (
        replayed_verdict != report.payload.verdict
        or replayed_status is not report.payload.status
        or replayed_status is not report.status
        or ledger != replayed_ledger
        or ledger_path.read_text(encoding="utf-8") != render_g2_adjoint_ledger(replayed_ledger)
    ):
        raise RuntimeError("Gate 8B replay verdict, status, or ledger drifted")
    payload = G2AdjointPayload(
        scope=build_g2_adjoint_scope(),
        config=config,
        attempt_marker=marker,
        sources=build_g2_adjoint_source_locks(),
        gate8a_fixture_dependency=gate8a_dependency,
        archives=report.payload.archives,
        evidence=recorded_evidence,
        trajectory_digests=replayed_trajectories,
        verdict=replayed_verdict,
        status=replayed_status,
        ledger=replayed_ledger,
        provenance=report.payload.provenance,
    )
    replayed = G2AdjointReport(
        schema_version="g2-adjoint-manifold-report-v2",
        status=replayed_status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )
    if replayed != report:
        raise RuntimeError("Gate 8B replay report or payload digest drifted")
    return replayed


def _fsync_directory(directory: EvidenceDirectory) -> None:
    descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _publish_g2_adjoint_checkpoint(request: _G2AdjointPublicationRequest) -> None:
    owned_paths = (
        G2_ADJOINT_ATTEMPT_MARKER_PATH,
        request.staging_directory.name,
        G2_ADJOINT_CHECKPOINT_DIRECTORY,
    )
    authorized = require_g2_adjoint_production_authorization(
        _G2AdjointProductionObservationRequest(
            repository_root=PROJECT_ROOT,
            output_directory=request.output_directory,
            owned_paths=owned_paths,
        )
    )
    if authorized != request.authorization:
        raise RuntimeError("Gate 8B publication authorization evidence drifted")
    live_authorization = observe_g2_adjoint_external_authorization(
        _G2AdjointAuthorizationObservationRequest(
            repository_root=PROJECT_ROOT,
            owned_paths=owned_paths,
        )
    )
    if (
        live_authorization != request.authorization
        or live_authorization.observation
        != request.report.payload.provenance.authorization_prepublication
    ):
        raise RuntimeError("Gate 8B live publication authorization drifted")
    staging_directory = request.staging_directory
    output_directory = request.output_directory
    marker_path = request.marker_path
    require_g2_adjoint_staging_directory(staging_directory)
    require_exact_g2_adjoint_staging_entries(staging_directory, True)
    canonical_marker = PROJECT_ROOT.joinpath(*ATTEMPT_MARKER_PATH.parts)
    if marker_path != canonical_marker:
        raise RuntimeError("Gate 8B publication marker identity drifted")
    require_g2_adjoint_canonical_path_parents(output_directory, marker_path)
    resolved_output = PROJECT_ROOT.resolve().joinpath(*CANONICAL_CHECKPOINT.parts)
    require_unchanged_g2_adjoint_staged_bytes(
        request.report,
        staging_directory,
        marker_path,
        request.report_sha256,
    )
    _publish_g2_checkpoint(staging_directory, resolved_output)


def g2_adjoint_report_exit_code(status: G2AdjointRunStatus) -> ExitCode:
    if status is G2AdjointRunStatus.PASSED:
        return 0
    if status is G2AdjointRunStatus.FAILED:
        return 1
    return 2


def require_unchanged_g2_adjoint_staged_bytes(
    report: G2AdjointReport,
    staging_directory: EvidenceDirectory,
    marker_path: EvidenceDirectory,
    report_sha256: Sha256Digest,
) -> GatePassedFlag:
    require_g2_adjoint_staging_directory(staging_directory)
    if (
        build_g2_adjoint_support_artifacts(
            staging_directory,
            marker_path,
        )
        != report.payload.provenance.artifacts
    ):
        raise RuntimeError("Gate 8B staged support bytes changed after replay")
    report_path = staging_directory / G2_ADJOINT_REPORT_FILENAME
    if (
        report_path.is_symlink()
        or not report_path.is_file()
        or sha256_file(report_path) != report_sha256
        or G2AdjointReport.model_validate_json(report_path.read_bytes(), strict=True) != report
    ):
        raise RuntimeError("Gate 8B staged report bytes changed after replay")
    return True


def _authorization_archive_member_projection(
    role: G2AdjointStructureArchiveRole,
    members: G2AdjointFieldMembers,
    structures: G2AdjointStructureFields,
) -> tuple[G2AdjointAuthorizationArchiveMemberProjection, ...]:
    coordinate_by_member = {
        (item.retention.archive_role, item.retention.member_name): item.coordinate
        for item in structures
        if isinstance(item.retention, G2AdjointArchivedStructureRetention)
    }
    expected_shape = AUTHORIZATION_ARCHIVE_SHAPE
    projected: list[G2AdjointAuthorizationArchiveMemberProjection] = []
    for name, disposition, field in members:
        if field.shape != expected_shape:
            raise RuntimeError("Gate 8B authorized archive member shape drifted")
        if disposition is G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD:
            projected.append(
                G2AdjointAuthorizationPhysicalArchiveMember(
                    name=name,
                    disposition=disposition,
                    shape=expected_shape,
                    dtype=ARCHIVE_DTYPE_NAME,
                    layout=ARCHIVE_LAYOUT,
                    index_order=ARCHIVE_INDEX_ORDER,
                    contiguity=ARCHIVE_CONTIGUITY,
                    coordinate=coordinate_by_member[(role, name)],
                )
            )
        else:
            projected.append(
                G2AdjointAuthorizationRawContaminationArchiveMember(
                    name=name,
                    disposition=disposition,
                    shape=expected_shape,
                    dtype=ARCHIVE_DTYPE_NAME,
                    layout=ARCHIVE_LAYOUT,
                    index_order=ARCHIVE_INDEX_ORDER,
                    contiguity=ARCHIVE_CONTIGUITY,
                )
            )
    return tuple(projected)


def _authorization_availability_projection(
    evidence: G2AdjointScientificEvidence,
) -> tuple[
    G2AdjointAuthorizationAvailabilityProjection,
    G2AdjointAuthorizationAvailabilityProjection,
    G2AdjointAuthorizationAvailabilityProjection,
    G2AdjointAuthorizationAvailabilityProjection,
    G2AdjointAuthorizationAvailabilityProjection,
    G2AdjointAuthorizationAvailabilityProjection,
]:
    projected: list[G2AdjointAuthorizationAvailabilityProjection] = []
    for item in evidence.projected_gradient_availabilities:
        if isinstance(item, G2AdjointAvailableProjectedGradient):
            projected.append(
                G2AdjointAuthorizationAvailableProjectedGradient(
                    schedule_run_id=item.schedule_run_id,
                    length_scale=item.length_scale,
                    direction_role=item.direction_role,
                    availability=item.availability,
                    projected_tangent_enstrophy=item.projected_tangent_enstrophy,
                    normalized_direction_id=item.normalized_direction_id,
                )
            )
        else:
            projected.append(
                G2AdjointAuthorizationUnavailableProjectedGradient(
                    schedule_run_id=item.schedule_run_id,
                    length_scale=item.length_scale,
                    direction_role=item.direction_role,
                    availability=item.availability,
                    projected_tangent_enstrophy=item.projected_tangent_enstrophy,
                )
            )
    if len(projected) != 6:
        raise RuntimeError("Gate 8B authorization availability count drifted")
    return (
        projected[0],
        projected[1],
        projected[2],
        projected[3],
        projected[4],
        projected[5],
    )


def _authorization_structure_projection(
    structures: G2AdjointStructureFields,
) -> tuple[G2AdjointAuthorizationStructureRecord, ...]:
    projected: list[G2AdjointAuthorizationStructureRecord] = []
    for item in structures:
        retention: (
            G2AdjointAuthorizationArchivedStructureRetention
            | G2AdjointAuthorizationRegeneratedStructureRetention
        )
        if isinstance(item.retention, G2AdjointArchivedStructureRetention):
            retention = G2AdjointAuthorizationArchivedStructureRetention(
                retention=item.retention.retention,
                archive_role=item.retention.archive_role,
                member_name=item.retention.member_name,
            )
        else:
            retention = G2AdjointAuthorizationRegeneratedStructureRetention(
                retention=item.retention.retention,
            )
        projected.append(
            G2AdjointAuthorizationStructureRecord(
                structure_id=item.structure_id,
                coordinate=item.coordinate,
                retention=retention,
            )
        )
    return tuple(projected)


def build_g2_adjoint_authorization_artifact_graph() -> G2AdjointAuthorizationArtifactGraph:
    checkpoint_filenames = (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_REPORT_FILENAME,
    )
    return G2AdjointAuthorizationArtifactGraph(
        attempt_marker_path=G2_ADJOINT_ATTEMPT_MARKER_PATH,
        checkpoint_directory=G2_ADJOINT_CHECKPOINT_DIRECTORY,
        root_staging_prefix=G2_ADJOINT_STAGING_DIRECTORY_PREFIX,
        pycache_path=G2_ADJOINT_PYCACHE_PREFIX,
        checkpoint_filenames=checkpoint_filenames,
        support_role_order=("attempt_marker", "config", "fixtures", "results", "ledger"),
        absent_repository_paths=(
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
            G2_ADJOINT_CHECKPOINT_DIRECTORY,
        ),
        absent_root_prefixes=(G2_ADJOINT_STAGING_DIRECTORY_PREFIX,),
        absent_absolute_paths=(G2_ADJOINT_PYCACHE_PREFIX,),
        nonzero_after_sealing_paths=(
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
            *(f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{name}" for name in checkpoint_filenames),
        ),
    )


def build_g2_adjoint_final_literal_serialization() -> G2AdjointFinalLiteralSerialization:
    return G2AdjointFinalLiteralSerialization(
        config_schema_version="g2-adjoint-manifold-config-v2",
        authorization_schema_version="g2-adjoint-manifold-production-authorization-v2",
        candidate_schema_version="g2-adjoint-manifold-final-literals-candidate-v2",
        attempt_marker_schema_version="g2-adjoint-manifold-attempt-v2",
        report_schema_version="g2-adjoint-manifold-report-v2",
        ledger_schema_version="g2-adjoint-manifold-ledger-v2",
        archive_format=ARCHIVE_FORMAT,
        archive_shape=AUTHORIZATION_ARCHIVE_SHAPE,
        archive_dtype=ARCHIVE_DTYPE_NAME,
        archive_layout=ARCHIVE_LAYOUT,
        archive_index_order=ARCHIVE_INDEX_ORDER,
        archive_contiguity=ARCHIVE_CONTIGUITY,
        json_encoding="UTF-8",
        json_layout="compact-model-field-order",
        line_terminator="LF",
    )


def project_g2_adjoint_final_literal_candidate(
    config: G2AdjointConfig,
    graph: G2AdjointNumericalGraph,
    evidence: G2AdjointScientificEvidence,
) -> G2AdjointFinalLiteralCandidate:
    ledger_row_ids = (
        *(row.row_id for row in evidence.gate_projections()),
        *(f"verdict:{name}" for name in G2AdjointGateVerdict.model_fields),
        "report:status",
    )
    run_rows = tuple(
        G2AdjointAuthorizationRunRow(
            run_id=run_id,
            wall_time_disposition="exogenous",
        )
        for run_id, _, _ in G2_ADJOINT_SCHEDULES
    )
    literal_graph = G2AdjointFinalLiteralGraph(
        availability_records=_authorization_availability_projection(evidence),
        fixture_archive_members=_authorization_archive_member_projection(
            G2AdjointStructureArchiveRole.FIXTURES,
            graph.fixture_members,
            graph.structure_fields,
        ),
        result_archive_members=_authorization_archive_member_projection(
            G2AdjointStructureArchiveRole.RESULTS,
            graph.result_members,
            graph.structure_fields,
        ),
        structure_records=_authorization_structure_projection(graph.structure_fields),
        ledger_row_ids=ledger_row_ids,
        ledger_row_count=len(ledger_row_ids),
        mandatory_ledger_row_count=sum(row_id.startswith("gate:") for row_id in ledger_row_ids),
        run_row_ids=(run_rows[0], run_rows[1], run_rows[2]),
        scientific_scope=G2AdjointAuthorizationScope(
            evidence_level="E2",
            classification="calibration",
            optimizer_certified=False,
            continuum_theorem_proved=False,
            clay_door="none",
        ),
    )
    serialization_literals = build_g2_adjoint_final_literal_serialization()
    v1_final_literals = load_g2_adjoint_v1_final_literals(PROJECT_ROOT)
    schema_fields = {
        "config_schema_version",
        "authorization_schema_version",
        "candidate_schema_version",
        "attempt_marker_schema_version",
        "report_schema_version",
        "ledger_schema_version",
    }
    if (
        config.model_dump_json(exclude={"schema_version", "run_id"})
        != v1_final_literals.config.model_dump_json(exclude={"schema_version", "run_id"})
        or literal_graph.model_dump_json() != v1_final_literals.literal_graph.model_dump_json()
        or serialization_literals.model_dump_json(exclude=schema_fields)
        != v1_final_literals.serialization_literals.model_dump_json(exclude=schema_fields)
    ):
        raise RuntimeError("Gate 8B v2 scientific graph drifted from frozen v1 literals")
    return G2AdjointFinalLiteralCandidate(
        schema_version="g2-adjoint-manifold-final-literals-candidate-v2",
        run_id=G2_ADJOINT_RUN_ID,
        config=config,
        source_closure_paths=G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS,
        effective_plan_prefix_locks=tuple(
            G2AdjointAuthorizationPlanLock(path=path, sha256=digest)
            for path, digest in G2_ADJOINT_PREREGISTRATION_LOCKS
        ),
        final_literals_amendment_path=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
        v1_preservation=G2AdjointV1PreservationLocks.frozen(),
        production_command=G2AdjointAuthorizationProductionCommand(
            working_directory=G2_ADJOINT_PRODUCTION_ROOT,
            operator_launcher=G2_ADJOINT_PRODUCTION_COMMAND,
            python_executable=G2_ADJOINT_PYTHON_EXECUTABLE,
            argv_suffix=("--output-directory", G2_ADJOINT_CHECKPOINT_DIRECTORY),
            orig_argv_suffix=(
                "-m",
                "ns_persistence.experiments.g2_adjoint_manifold",
                "--output-directory",
                G2_ADJOINT_CHECKPOINT_DIRECTORY,
            ),
            module="ns_persistence.experiments.g2_adjoint_manifold",
            output_path=G2_ADJOINT_CHECKPOINT_DIRECTORY,
        ),
        retained_replay_command=G2_ADJOINT_REPLAY_COMMAND,
        runtime_locks=G2AdjointAuthorizationRuntimeLocks(
            python_version=platform.python_version(),
            numpy_version=np.__version__,
            pydantic_version=pydantic.__version__,
            project_version=version("ns-persistence"),
            numerical_thread_environment=_frozen_environment()[3:7],
            virtual_environment=G2_ADJOINT_VIRTUAL_ENV,
            uv_cache_directory=G2_ADJOINT_UV_CACHE_DIRECTORY,
            uv_executable=G2_ADJOINT_UV_EXECUTABLE,
            uv_run_recursion_depth=G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
            python_dont_write_bytecode="1",
            python_pycache_prefix=G2_ADJOINT_PYCACHE_PREFIX,
            requested_worker_count=1,
            effective_worker_count=1,
            platform_identifier=platform.platform(),
            machine_identifier=platform.machine(),
            git_object_format="sha1",
        ),
        git_preconditions=G2AdjointAuthorizationGitPreconditions(
            detached_head=True,
            pre_attempt_porcelain_v1_z_sha256=sha256(b"").hexdigest(),
            replace_objects_disabled=True,
            grafts_absent=True,
            git_config_overrides_absent=True,
            tags_pointing_at_target=(G2_ADJOINT_AUTHORIZATION_TAG_NAME,),
        ),
        artifact_graph=build_g2_adjoint_authorization_artifact_graph(),
        literal_graph=literal_graph,
        serialization_literals=serialization_literals,
    )


def build_g2_adjoint_final_literal_candidate() -> G2AdjointFinalLiteralCandidate:
    require_frozen_g2_adjoint_runtime_environment()
    require_g2_adjoint_preregistration_locks(PROJECT_ROOT)
    require_g2_adjoint_v2_source_closure_construction(PROJECT_ROOT)
    config = frozen_g2_adjoint_config()
    graph = build_g2_adjoint_numerical_graph(config)
    computation = build_g2_adjoint_scientific_computation(graph)
    return project_g2_adjoint_final_literal_candidate(config, graph, computation.evidence)


def render_g2_adjoint_final_literals() -> BinaryContent:
    return build_g2_adjoint_final_literal_candidate().canonical_json_line()


def build_g2_adjoint_authorization_manifest() -> G2AdjointAuthorizationManifest:
    require_frozen_g2_adjoint_runtime_environment()
    target_commit = _observe_g2_adjoint_authorization_candidate_commit()
    final_literals = load_g2_adjoint_final_literals(PROJECT_ROOT)
    authority = G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    if authority is None:
        raise RuntimeError("Gate 8B v2 final-literal authority is not compiled")
    source_closure = tuple(
        G2AdjointAuthorizationSourceFile.model_validate(
            _regular_file_digest(path).model_dump(),
            strict=True,
        )
        for path in G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS
    )
    manifest = G2AdjointAuthorizationManifest.from_final_literals(
        target_commit,
        source_closure,
        final_literals,
        authority.amendment_sha256,
    )
    require_g2_adjoint_manifest_matches_final_literals(manifest, final_literals)
    if _observe_g2_adjoint_authorization_candidate_commit() != target_commit:
        raise RuntimeError("Gate 8B authorization renderer state changed during manifest build")
    return manifest


def render_g2_adjoint_authorization_candidate() -> BinaryContent:
    manifest = build_g2_adjoint_authorization_manifest()
    raw_tag = manifest.raw_tag_bytes(_commit_epoch(PROJECT_ROOT, manifest.target_commit))
    if _observe_g2_adjoint_authorization_candidate_commit() != manifest.target_commit:
        raise RuntimeError("Gate 8B authorization renderer state changed during tag build")
    return raw_tag


def _require_authorized_g2_adjoint_output_graph(
    authorization: G2AdjointAuthorizationEvidence,
    graph: G2AdjointNumericalGraph,
    evidence: G2AdjointScientificEvidence,
    ledger: G2AdjointLedgerDocument,
) -> GatePassedFlag:
    manifest = authorization.raw_tag.manifest
    fixture_members = _authorization_archive_member_projection(
        G2AdjointStructureArchiveRole.FIXTURES,
        graph.fixture_members,
        graph.structure_fields,
    )
    result_members = _authorization_archive_member_projection(
        G2AdjointStructureArchiveRole.RESULTS,
        graph.result_members,
        graph.structure_fields,
    )
    ledger_row_ids = tuple(row.row_id for row in ledger.rows)
    scientific_scope = build_g2_adjoint_scope()
    if (
        fixture_members != manifest.fixture_archive_members
        or result_members != manifest.result_archive_members
        or _authorization_structure_projection(graph.structure_fields) != manifest.structure_records
        or _authorization_availability_projection(evidence) != manifest.availability_records
        or ledger_row_ids != manifest.ledger_row_ids
        or len(ledger_row_ids) != manifest.ledger_row_count
        or sum(row_id.startswith("gate:") for row_id in ledger_row_ids)
        != manifest.mandatory_ledger_row_count
        or tuple((row.run_id, "exogenous") for row in ledger.run_rows)
        != tuple((row.run_id, row.wall_time_disposition) for row in manifest.run_row_ids)
        or (
            scientific_scope.evidence_level,
            scientific_scope.classification,
            scientific_scope.optimizer_certified,
            scientific_scope.continuum_theorem_proved,
            scientific_scope.clay_door,
        )
        != (
            manifest.scientific_scope.evidence_level,
            manifest.scientific_scope.classification,
            manifest.scientific_scope.optimizer_certified,
            manifest.scientific_scope.continuum_theorem_proved,
            manifest.scientific_scope.clay_door,
        )
    ):
        raise RuntimeError("Gate 8B output graph is not authorized by the final amendment")
    return True


def _require_authorized_g2_adjoint_provenance(
    authorization: G2AdjointAuthorizationEvidence,
    provenance: G2AdjointProvenance,
) -> GatePassedFlag:
    process = provenance.process
    manifest = authorization.raw_tag.manifest
    expected_command = G2AdjointAuthorizationProductionCommand(
        working_directory=G2_ADJOINT_PRODUCTION_ROOT,
        operator_launcher=G2_ADJOINT_PRODUCTION_COMMAND,
        python_executable=G2_ADJOINT_PYTHON_EXECUTABLE,
        argv_suffix=("--output-directory", G2_ADJOINT_CHECKPOINT_DIRECTORY),
        orig_argv_suffix=(
            "-m",
            "ns_persistence.experiments.g2_adjoint_manifold",
            "--output-directory",
            G2_ADJOINT_CHECKPOINT_DIRECTORY,
        ),
        module="ns_persistence.experiments.g2_adjoint_manifold",
        output_path=G2_ADJOINT_CHECKPOINT_DIRECTORY,
    )
    environment = provenance.environment
    expected_runtime = G2AdjointAuthorizationRuntimeLocks(
        python_version=provenance.python_version,
        numpy_version=provenance.numpy_version,
        pydantic_version=provenance.pydantic_version,
        project_version=provenance.project_version,
        numerical_thread_environment=(
            environment[3],
            environment[4],
            environment[5],
            environment[6],
        ),
        virtual_environment=G2_ADJOINT_VIRTUAL_ENV,
        uv_cache_directory=G2_ADJOINT_UV_CACHE_DIRECTORY,
        uv_executable=G2_ADJOINT_UV_EXECUTABLE,
        uv_run_recursion_depth=G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
        python_dont_write_bytecode="1",
        python_pycache_prefix=G2_ADJOINT_PYCACHE_PREFIX,
        requested_worker_count=1,
        effective_worker_count=1,
        platform_identifier=platform.platform(),
        machine_identifier=platform.machine(),
        git_object_format="sha1",
    )
    source_closure = tuple(
        G2AdjointAuthorizationSourceFile.model_validate(item.model_dump(), strict=True)
        for item in provenance.final_snapshot.source_closure
    )
    if (
        process.working_directory != expected_command.working_directory
        or process.python_executable != expected_command.python_executable
        or process.original_argv[1:] != expected_command.orig_argv_suffix
        or process.process_argv[1:] != expected_command.argv_suffix
        or process.original_argv[0] != process.python_executable
        or process.uv_executable != G2_ADJOINT_UV_EXECUTABLE
        or process.uv_run_recursion_depth != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
        or expected_command != manifest.production_command
        or expected_runtime != manifest.runtime_locks
        or source_closure != manifest.source_closure
    ):
        raise RuntimeError("Gate 8B provenance is not authorized by the final amendment")
    return True


def seal_and_publish_g2_adjoint_checkpoint(
    assembly: _ReportAssembly,
    marker_path: EvidenceDirectory,
    output_directory: EvidenceDirectory,
    authorization: G2AdjointAuthorizationEvidence,
) -> G2AdjointReport:
    owned_paths = (
        G2_ADJOINT_ATTEMPT_MARKER_PATH,
        assembly.staging,
        G2_ADJOINT_CHECKPOINT_DIRECTORY,
    )
    sealing_authorization = require_g2_adjoint_production_authorization(
        _G2AdjointProductionObservationRequest(
            repository_root=PROJECT_ROOT,
            output_directory=output_directory,
            owned_paths=owned_paths,
        )
    )
    if sealing_authorization != authorization:
        raise RuntimeError("Gate 8B sealing authorization evidence drifted")
    staging_directory = PROJECT_ROOT.joinpath(*PurePosixPath(assembly.staging).parts)
    require_g2_adjoint_staging_directory(staging_directory)
    require_exact_g2_adjoint_staging_entries(staging_directory, False)
    report = build_g2_adjoint_report(assembly)
    _require_authorized_g2_adjoint_provenance(authorization, report.payload.provenance)
    write_g2_adjoint_report(staging_directory, report)
    report_path = staging_directory / G2_ADJOINT_REPORT_FILENAME
    report_sha256 = sha256_file(report_path)
    strict_report = G2AdjointReport.model_validate_json(report_path.read_bytes(), strict=True)
    if strict_report != report:
        raise RuntimeError("strict Gate 8B report load changed the report")
    replay_g2_adjoint_report(staging_directory, marker_path)
    _fsync_directory(staging_directory)
    source_paths = tuple(item.path for item in assembly.final_snapshot.source_closure)
    live_snapshot = capture_g2_adjoint_source_snapshot(source_paths)
    require_unchanged_g2_adjoint_source_state(
        assembly.final_snapshot,
        live_snapshot,
        owned_paths,
    )
    require_g2_adjoint_source_locks(live_snapshot)
    require_frozen_g2_adjoint_runtime_environment()
    _publish_g2_adjoint_checkpoint(
        _G2AdjointPublicationRequest(
            staging_directory=staging_directory,
            output_directory=output_directory,
            report=report,
            marker_path=marker_path,
            report_sha256=report_sha256,
            authorization=authorization,
        )
    )
    return report


def run_g2_adjoint_manifold(
    output_directory: EvidenceDirectory,
    timestamp: AwareTimestamp | None = None,
) -> G2AdjointReport:
    if output_directory != CANONICAL_CHECKPOINT:
        raise RuntimeError("Gate 8B output argument is not the exact canonical path")
    require_g2_adjoint_authorization_ref_installed(PROJECT_ROOT)
    process = observed_g2_adjoint_process()
    marker_path = PROJECT_ROOT.joinpath(*ATTEMPT_MARKER_PATH.parts)
    started_at = timestamp or datetime.now(UTC)
    marker = create_g2_adjoint_attempt_marker(
        marker_path,
        started_at,
        process,
    )
    staging_directory: EvidenceDirectory | None = None
    try:
        require_g2_adjoint_canonical_path_parents(output_directory, marker_path)
        if output_directory.exists() or output_directory.is_symlink():
            raise FileExistsError(f"Gate 8B checkpoint already exists: {output_directory}")
        if any(
            child.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
            for child in PROJECT_ROOT.iterdir()
        ):
            raise FileExistsError("Gate 8B staging directory already exists")
        authorization = require_g2_adjoint_production_authorization(
            _G2AdjointProductionObservationRequest(
                repository_root=PROJECT_ROOT,
                output_directory=output_directory,
                owned_paths=(G2_ADJOINT_ATTEMPT_MARKER_PATH,),
            )
        )
        require_frozen_g2_adjoint_invocation(output_directory, process)
        source_paths = tuple(item.path for item in authorization.raw_tag.manifest.source_closure)
        config = frozen_g2_adjoint_config()
        preflight = capture_g2_adjoint_source_snapshot(source_paths)
        require_g2_adjoint_source_locks(preflight)
        staging_directory = create_g2_adjoint_staging_directory()
        staging_name = staging_directory.name
        owned_paths = (
            G2_ADJOINT_CHECKPOINT_DIRECTORY,
            staging_name,
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
        )
        gate8a_dependency, _ = load_and_verify_gate8a_fixture_dependency(PROJECT_ROOT)
        graph = build_g2_adjoint_numerical_graph(config)
        computation = build_g2_adjoint_scientific_computation(graph)
        verdict = build_g2_adjoint_verdict(computation.evidence)
        status = G2AdjointRunStatus.PASSED if verdict.passed else G2AdjointRunStatus.FAILED
        ledger = build_g2_adjoint_ledger(
            config,
            computation.evidence,
            verdict,
            status,
            computation.wall_times,
        )
        _require_authorized_g2_adjoint_output_graph(
            authorization,
            graph,
            computation.evidence,
            ledger,
        )
        prepublication = capture_g2_adjoint_source_snapshot(source_paths)
        require_unchanged_g2_adjoint_source_state(preflight, prepublication, owned_paths)
        config_path = staging_directory / G2_ADJOINT_CONFIG_FILENAME
        _write_text_file(config_path, config.model_dump_json(indent=2) + "\n")
        if G2AdjointConfig.model_validate_json(config_path.read_bytes(), strict=True) != config:
            raise RuntimeError("strict Gate 8B staged config load changed the config")
        archives = (
            write_canonical_g2_adjoint_archive(
                staging_directory / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
                "fixtures",
                f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
                graph.fixture_members,
            ),
            write_canonical_g2_adjoint_archive(
                staging_directory / G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
                "results",
                f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
                graph.result_members,
            ),
        )
        read_and_verify_g2_adjoint_archive(
            archives[0],
            staging_directory / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        )
        read_and_verify_g2_adjoint_archive(
            archives[1],
            staging_directory / G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        )
        _write_text_file(
            staging_directory / G2_ADJOINT_LEDGER_FILENAME,
            render_g2_adjoint_ledger(ledger),
        )
        artifacts = build_g2_adjoint_support_artifacts(staging_directory, marker_path)
        final_snapshot = capture_g2_adjoint_source_snapshot(source_paths)
        require_unchanged_g2_adjoint_source_state(preflight, final_snapshot, owned_paths)
        prepublication_authorization = observe_g2_adjoint_external_authorization(
            _G2AdjointAuthorizationObservationRequest(
                repository_root=PROJECT_ROOT,
                owned_paths=owned_paths,
            )
        )
        if prepublication_authorization != authorization:
            raise RuntimeError("Gate 8B prepublication authorization drifted")
        assembly = _ReportAssembly(
            config=config,
            marker=marker,
            preflight=preflight,
            prepublication=prepublication,
            final_snapshot=final_snapshot,
            authorization_preflight=authorization.observation,
            authorization_prepublication=prepublication_authorization.observation,
            staging=staging_name,
            archives=archives,
            gate8a_dependency=gate8a_dependency,
            evidence=computation.evidence,
            trajectory_digests=g2_adjoint_trajectory_digests(graph),
            wall_times=computation.wall_times,
            artifacts=artifacts,
            process=process,
        )
        return seal_and_publish_g2_adjoint_checkpoint(
            assembly,
            marker_path,
            output_directory,
            authorization,
        )
    except Exception:
        if staging_directory is not None and (
            staging_directory.exists() or staging_directory.is_symlink()
        ):
            try:
                cleanup_g2_adjoint_staging_directory(staging_directory)
            except (OSError, RuntimeError) as cleanup_error:
                raise RuntimeError(
                    "Gate 8B infrastructure failure left an untrusted staging path"
                ) from cleanup_error
        raise


def parse_g2_adjoint_cli_arguments(
    arguments: Sequence[NonblankText] | None = None,
) -> _CliArguments:
    parser = argparse.ArgumentParser(description="Run the frozen G2 Gate 8B adjoint calibration")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--output-directory",
        type=Path,
    )
    mode.add_argument(
        "--replay-checkpoint",
        type=Path,
    )
    mode.add_argument(
        "--render-final-literals",
        action="store_true",
    )
    mode.add_argument(
        "--render-authorization-candidate",
        action="store_true",
    )
    return _CliArguments.model_validate(vars(parser.parse_args(arguments)), strict=True)


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    logging.basicConfig(level=logging.INFO)
    try:
        cli = parse_g2_adjoint_cli_arguments(arguments)
        if cli.render_final_literals:
            sys.stdout.buffer.write(render_g2_adjoint_final_literals())
            sys.stdout.buffer.flush()
            return 0
        if cli.render_authorization_candidate:
            sys.stdout.buffer.write(render_g2_adjoint_authorization_candidate())
            sys.stdout.buffer.flush()
            return 0
        if cli.replay_checkpoint is not None:
            require_frozen_g2_adjoint_runtime_environment()
            process = observed_g2_adjoint_process()
            require_frozen_g2_adjoint_replay_invocation(cli.replay_checkpoint, process)
            marker_path = PROJECT_ROOT.joinpath(*ATTEMPT_MARKER_PATH.parts)
            report = replay_g2_adjoint_report(cli.replay_checkpoint, marker_path)
            return g2_adjoint_report_exit_code(report.status)
        if cli.output_directory is None:
            raise RuntimeError("Gate 8B CLI mode is incomplete")
        report = run_g2_adjoint_manifold(cli.output_directory)
    except Exception:
        logger.exception("Gate 8B infrastructure failure")
        return 2
    return g2_adjoint_report_exit_code(report.status)


if __name__ == "__main__":
    raise SystemExit(main())
