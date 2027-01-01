from __future__ import annotations

import ast
import errno
import gc
import inspect
import logging
import multiprocessing
import os
import resource
import signal
import stat
import struct
import sys
import time
from collections.abc import Callable, Iterator
from copy import copy
from hashlib import sha256
from multiprocessing.connection import Connection
from multiprocessing.process import BaseProcess
from pathlib import Path, PurePosixPath
from types import TracebackType
from typing import Annotated, BinaryIO, Literal, Self, cast

import numpy as np
import pytest
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator

from ns_persistence import g2_optimizer_evaluator as evaluator
from ns_persistence import types as persistence_types
from ns_persistence.experiments import g2_adjoint_manifold as sealed_gate8b
from ns_persistence.g2_adjoint_models import G2AdjointIntegrationConfig
from ns_persistence.g2_optimizer import (
    evaluate_optimizer_fixed_enstrophy_geometry,
    retract_to_enstrophy,
)
from ns_persistence.g2_optimizer_evaluator import (
    G2OptimizerEvaluatorContext,
    audit_g2_scratch,
    build_checkpoint_schedule,
    evaluate_checkpointed_adjoint,
    evaluate_state_only,
    evaluate_state_tangent,
)
from ns_persistence.g2_optimizer_models import (
    G2AcceptedAdjointEnvelope,
    G2AdjointCapability,
    G2AdjointFailure,
    G2CalibrationAdjointRequest,
    G2CalibrationAdjointResult,
    G2CalibrationCheckpointPolicy,
    G2CheckpointManifest,
    G2CheckpointSchedule,
    G2ComputationFailurePoint,
    G2DeterministicAdjointFailure,
    G2FailureCoordinates,
    G2FailurePoint,
    G2FailureRecordAtomicWriteFailure,
    G2FailureRecordPreparationWriteFailure,
    G2FailureRecordWriteFailure,
    G2FinalizationFailurePoint,
    G2LifecycleFailurePoint,
    G2ObjectiveAdjointRequest,
    G2ObjectiveAdjointResult,
    G2ObjectiveEvaluationRecord,
    G2OperationalAdjointFailure,
    G2OptimizerFixedEnstrophyGeometryRequest,
    G2PerCallOperationTrace,
    G2PrecleanupAdjointRecord,
    G2ProductionCheckpointPolicy,
    G2ProductionH1Metric,
    G2ResourceCleanupFailurePoint,
    G2RetractionRequest,
    G2ReverseStepDigest,
    G2ScratchAuditAccepted,
    G2ScratchAuditAcceptedAndPrecleanup,
    G2ScratchAuditFailure,
    G2ScratchAuditInvalid,
    G2ScratchAuditPrecleanup,
    G2ScratchAuditRequest,
    G2SetupFailurePoint,
    G2StateOnlyRequest,
    G2StateTangentRequest,
    G2StorageEvidence,
    G2TrajectoryContext,
    G2WriterFailurePoint,
)
from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArtifactPath,
    BinaryContent,
    FourierVelocityField,
    G2AdjointPairingKind,
    G2BufferSliceByteLength,
    G2CheckpointStride,
    G2HistoricalByteCount,
    G2OptimizerScratchDirectory,
    G2ResidentSetSizeKiB,
    G2ReverseStepCount,
    G2TransformCount,
    IntegrationStepCount,
    Sha256Digest,
    StateAdjointIntegrationStepFields,
    StepIndex,
    freeze_optimizer_fourier_field,
)

type _ReverseDigestOracle = tuple[tuple[StepIndex, Sha256Digest, Sha256Digest, Sha256Digest], ...]
type _EvaluatorRequestKind = Literal[
    "state_only",
    "state_tangent",
    "objective_adjoint",
    "calibration_adjoint",
]
type _Gate8BParityOracle = tuple[
    G2AdjointIntegrationConfig,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    _ReverseDigestOracle,
    FourierVelocityField,
    FourierVelocityField,
]
type _RssVariant = Literal["baseline", "stacked", "bytes", "cache"]
type _RssMutantVariant = Literal["stacked", "bytes", "cache"]
type _RssJobIdentity = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{0,63}$")]
type _RssProcessId = Annotated[int, Field(gt=0)]
type _RssWireByteCount = Annotated[int, Field(ge=0, le=1_048_576)]
type _RssFailurePhase = Literal[
    "environment_validation",
    "process_start",
    "worker_receive",
    "worker_exit",
    "trailing_ipc",
    "measurement_execution",
    "cleanup",
]
type _RssFailureCode = Literal[
    "protocol_failure",
    "environment_failure",
    "start_failure",
    "timeout",
    "missing_evidence",
    "invalid_evidence",
    "nonzero_exit",
    "trailing_evidence",
    "cleanup_failure",
]
type _RssProtocolDigest = Literal[
    "75099e0cc4aad8f446b36a66e89260e9dceeb30177a15230b07011895d39e98e"
]
type _RssSpawnMethod = Literal["spawn"]
type _RssReceiverRole = Literal["coordinator", "worker"]
type _RssWorkerBehavior = Literal[
    "canonical",
    "timeout",
    "missing_record",
    "eof_while_alive",
    "two_records",
    "bytes_after_record",
    "oversized_response",
    "wrong_job_identity",
    "wrong_variant",
    "wrong_pid",
    "wrong_ppid",
    "wrong_role",
    "invalid_response",
    "worker_failure",
    "nonzero_after_record",
    "signal_exit",
]
type _RssTimeoutSeconds = Annotated[float, Field(gt=0.0)]
type _RssCleanupAction = Literal[
    "child_terminate",
    "child_reap_join",
    "child_kill",
    "child_kill_join",
    "child_process_close",
    "child_command_receive_close",
    "child_command_send_close",
    "child_evidence_receive_close",
    "child_evidence_send_close",
    "coordinator_terminate",
    "coordinator_reap_join",
    "coordinator_kill",
    "coordinator_kill_join",
    "coordinator_process_close",
    "coordinator_command_receive_close",
    "coordinator_command_send_close",
    "coordinator_response_receive_close",
    "coordinator_response_send_close",
]
type _RssLifecycleAction = Literal[
    "process_start",
    "command_send",
    "response_poll",
    "response_receive",
    "response_decode",
    "process_join",
    "exit_status",
    "trailing_eof_receive",
    "shutdown_send",
    "shutdown_receive",
    "shutdown_decode",
    "shutdown_join",
    "shutdown_exit_status",
    "shutdown_trailing_eof_receive",
]
type _RssFaultTiming = Literal["before", "after"]
type _RssInjectedExceptionKind = Literal["oserror", "keyboard_interrupt"]
type _RssCoordinatorResponseBehavior = Literal[
    "oversized_response",
    "missing_record",
    "ordinary_two_records",
    "ordinary_eof_after_record",
    "shutdown_trailing_record",
]
type _RssFailurePair = tuple[_RssFailurePhase, _RssFailureCode]
type _RssFailureMatrixEntry = tuple[BaseModel, frozenset[_RssFailurePair]]
type _AllocationField = Literal[
    "accepted_state",
    "checkpoint_load",
    "regenerated_state",
    "comparison_chunk",
    "terminal_state_snapshot",
    "terminal_tangent_snapshot",
    "accepted_initial_replay",
    "initial_adjoint_covector_snapshot",
    "raw_checkpoint_file",
]
type _MutationDelta = Literal[-1, 1]
type _HiddenHistory = np.ndarray | bytes | list[np.ndarray]

logger = logging.getLogger(__name__)


class _RssChildRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    step_count: IntegrationStepCount
    checkpoint_stride: G2CheckpointStride
    variant: _RssVariant
    scratch_directory: G2OptimizerScratchDirectory


class _RssReadinessCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["readiness_command"] = "readiness_command"


class _RssProbeCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["probe_command"] = "probe_command"
    job_identity: _RssJobIdentity


class _RssMeasurementCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["measurement_command"] = "measurement_command"
    job_identity: _RssJobIdentity
    step_count: IntegrationStepCount
    checkpoint_stride: G2CheckpointStride
    variant: _RssVariant
    scratch_directory: G2OptimizerScratchDirectory


class _RssShutdownCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["shutdown_command"] = "shutdown_command"


type _RssCoordinatorCommand = Annotated[
    _RssReadinessCommand | _RssProbeCommand | _RssMeasurementCommand | _RssShutdownCommand,
    Field(discriminator="message_kind"),
]
type _RssWorkerCommand = Annotated[
    _RssProbeCommand | _RssMeasurementCommand,
    Field(discriminator="message_kind"),
]


class _RssScenario(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    step_count: IntegrationStepCount
    checkpoint_stride: G2CheckpointStride
    variant: Literal["stacked", "bytes", "cache"]
    hidden_history_bytes: G2HistoricalByteCount
    rss_threshold_kib: G2ResidentSetSizeKiB


class _RssScientificEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    terminal_state_sha256: Sha256Digest
    terminal_covector_sha256: Sha256Digest
    initial_covector_sha256: Sha256Digest
    objective_sha256: Sha256Digest
    objective_binary64_sha256: Sha256Digest
    reverse_step_sha256: tuple[Sha256Digest, ...]
    checkpoint_sha256: tuple[Sha256Digest, ...]
    operation_trace_sha256: Sha256Digest
    observed_forward_fft: G2TransformCount
    observed_inverse_fft: G2TransformCount
    forward_steps: IntegrationStepCount
    regenerated_steps: G2ReverseStepCount
    reverse_steps: G2ReverseStepCount
    allocations_sha256: Sha256Digest
    storage: G2StorageEvidence


class _RssChildEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    variant: _RssVariant
    peak_rss_kib: G2ResidentSetSizeKiB
    hidden_history_bytes: G2HistoricalByteCount
    hidden_history_sha256: Sha256Digest | None
    barrier_count: IntegrationStepCount
    scientific: _RssScientificEvidence


class _RssWorkerProbeSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["worker_probe_success"] = "worker_probe_success"
    job_identity: _RssJobIdentity
    worker_pid: _RssProcessId
    worker_ppid: _RssProcessId
    worker_start_method: _RssSpawnMethod
    entry_rss_kib: G2ResidentSetSizeKiB
    protocol_digest: _RssProtocolDigest


class _RssWorkerMeasurementSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["worker_measurement_success"] = "worker_measurement_success"
    job_identity: _RssJobIdentity
    variant: _RssVariant
    worker_pid: _RssProcessId
    worker_ppid: _RssProcessId
    worker_start_method: _RssSpawnMethod
    peak_rss_kib: G2ResidentSetSizeKiB
    hidden_history_bytes: G2HistoricalByteCount
    hidden_history_sha256: Sha256Digest | None
    barrier_count: IntegrationStepCount
    scientific: _RssScientificEvidence
    protocol_digest: _RssProtocolDigest


class _RssProtocolFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["protocol_failure"] = "protocol_failure"
    receiving_role: Literal["coordinator", "worker"]
    failure_code: Literal["protocol_failure"] = "protocol_failure"
    protocol_digest: _RssProtocolDigest


class _RssWorkerProbeFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["worker_probe_failure"] = "worker_probe_failure"
    failure_origin: Literal["worker_reported"] = "worker_reported"
    job_identity: _RssJobIdentity
    failure_phase: Literal["environment_validation"] = "environment_validation"
    failure_code: Literal["environment_failure"] = "environment_failure"
    worker_pid: _RssProcessId
    worker_ppid: _RssProcessId
    worker_start_method: _RssSpawnMethod
    protocol_digest: _RssProtocolDigest


class _RssWorkerMeasurementFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["worker_measurement_failure"] = "worker_measurement_failure"
    failure_origin: Literal["worker_reported"] = "worker_reported"
    job_identity: _RssJobIdentity
    variant: _RssVariant
    failure_phase: Literal["environment_validation", "measurement_execution"]
    failure_code: Literal["environment_failure", "invalid_evidence"]
    worker_pid: _RssProcessId
    worker_ppid: _RssProcessId
    worker_start_method: _RssSpawnMethod
    protocol_digest: _RssProtocolDigest

    @model_validator(mode="after")
    def require_reachable_failure_pair(self) -> Self:
        reachable = (
            ("environment_validation", "environment_failure"),
            ("measurement_execution", "invalid_evidence"),
        )
        if (self.failure_phase, self.failure_code) not in reachable:
            raise ValueError("Packet2B RSS measurement worker failure pair is unreachable")
        return self


type _RssWorkerResponse = Annotated[
    _RssWorkerProbeSuccess
    | _RssWorkerMeasurementSuccess
    | _RssProtocolFailure
    | _RssWorkerProbeFailure
    | _RssWorkerMeasurementFailure,
    Field(discriminator="message_kind"),
]


class _RssReadinessSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_readiness_success"] = "coordinator_readiness_success"
    coordinator_pid: _RssProcessId
    coordinator_ppid: _RssProcessId
    coordinator_start_method: _RssSpawnMethod
    start_rss_kib: G2ResidentSetSizeKiB
    protocol_digest: _RssProtocolDigest


class _RssBrokerProbeSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_probe_success"] = "coordinator_probe_success"
    job_identity: _RssJobIdentity
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    worker: _RssWorkerProbeSuccess
    protocol_digest: _RssProtocolDigest


class _RssMeasurementSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_measurement_success"] = "coordinator_measurement_success"
    job_identity: _RssJobIdentity
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    worker: _RssWorkerMeasurementSuccess
    protocol_digest: _RssProtocolDigest


class _RssShutdownSuccess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_shutdown_success"] = "coordinator_shutdown_success"
    coordinator_pid: _RssProcessId
    protocol_digest: _RssProtocolDigest


class _RssReadinessFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_readiness_failure"] = "coordinator_readiness_failure"
    failure_phase: Literal["environment_validation"] = "environment_validation"
    failure_code: Literal["environment_failure"] = "environment_failure"
    coordinator_pid: _RssProcessId
    protocol_digest: _RssProtocolDigest


class _RssCleanupSecondaryFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    action: _RssCleanupAction
    exception_kind: _RssInjectedExceptionKind


class _RssProcessStartReason(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    failure_kind: Literal["process_start"] = "process_start"
    failure_phase: Literal["process_start"] = "process_start"
    failure_code: Literal["start_failure"] = "start_failure"


class _RssCleanupReason(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    failure_kind: Literal["cleanup"] = "cleanup"
    failure_phase: Literal["cleanup"] = "cleanup"
    failure_code: Literal["cleanup_failure"] = "cleanup_failure"


type _RssPrestartFailureReason = Annotated[
    _RssProcessStartReason | _RssCleanupReason,
    Field(discriminator="failure_kind"),
]


class _RssLauncherFailureObservation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    failure_origin: Literal["launcher_observed"] = "launcher_observed"
    worker_pid: _RssProcessId
    failure_phase: Literal["worker_receive", "worker_exit", "trailing_ipc", "cleanup"]
    failure_code: Literal[
        "timeout",
        "missing_evidence",
        "invalid_evidence",
        "nonzero_exit",
        "trailing_evidence",
        "cleanup_failure",
    ]

    @model_validator(mode="after")
    def require_reachable_failure_pair(self) -> Self:
        reachable = (
            ("worker_receive", "timeout"),
            ("worker_receive", "missing_evidence"),
            ("worker_receive", "invalid_evidence"),
            ("worker_exit", "timeout"),
            ("worker_exit", "nonzero_exit"),
            ("trailing_ipc", "trailing_evidence"),
            ("cleanup", "cleanup_failure"),
        )
        if (self.failure_phase, self.failure_code) not in reachable:
            raise ValueError("Packet2B RSS launcher failure pair is unreachable")
        return self


type _RssProbeFailureDetail = Annotated[
    _RssLauncherFailureObservation | _RssWorkerProbeFailure,
    Field(discriminator="failure_origin"),
]
type _RssMeasurementFailureDetail = Annotated[
    _RssLauncherFailureObservation | _RssWorkerMeasurementFailure,
    Field(discriminator="failure_origin"),
]


class _RssProbeStartFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_probe_start_failure"] = "coordinator_probe_start_failure"
    job_identity: _RssJobIdentity
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    reason: _RssPrestartFailureReason
    secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = ()
    protocol_digest: _RssProtocolDigest


class _RssMeasurementStartFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_measurement_start_failure"] = (
        "coordinator_measurement_start_failure"
    )
    job_identity: _RssJobIdentity
    variant: _RssVariant
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    reason: _RssPrestartFailureReason
    secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = ()
    protocol_digest: _RssProtocolDigest


class _RssProbeWorkerFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_probe_worker_failure"] = "coordinator_probe_worker_failure"
    job_identity: _RssJobIdentity
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    detail: _RssProbeFailureDetail
    secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = ()
    protocol_digest: _RssProtocolDigest


class _RssMeasurementWorkerFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_measurement_worker_failure"] = (
        "coordinator_measurement_worker_failure"
    )
    job_identity: _RssJobIdentity
    variant: _RssVariant
    coordinator_pid: _RssProcessId
    launcher_rss_kib: G2ResidentSetSizeKiB
    detail: _RssMeasurementFailureDetail
    secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = ()
    protocol_digest: _RssProtocolDigest


class _RssShutdownFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    message_kind: Literal["coordinator_shutdown_failure"] = "coordinator_shutdown_failure"
    coordinator_pid: _RssProcessId
    failure_phase: Literal["cleanup"] = "cleanup"
    failure_code: Literal["cleanup_failure"] = "cleanup_failure"
    secondary_failures: tuple[_RssCleanupSecondaryFailure, ...]
    protocol_digest: _RssProtocolDigest


type _RssCoordinatorResponse = Annotated[
    _RssReadinessSuccess
    | _RssBrokerProbeSuccess
    | _RssMeasurementSuccess
    | _RssShutdownSuccess
    | _RssProtocolFailure
    | _RssReadinessFailure
    | _RssProbeStartFailure
    | _RssMeasurementStartFailure
    | _RssProbeWorkerFailure
    | _RssMeasurementWorkerFailure
    | _RssShutdownFailure,
    Field(discriminator="message_kind"),
]


_RSS_COORDINATOR_COMMAND_ADAPTER: TypeAdapter[_RssCoordinatorCommand] = TypeAdapter(
    _RssCoordinatorCommand
)
_RSS_WORKER_COMMAND_ADAPTER: TypeAdapter[_RssWorkerCommand] = TypeAdapter(_RssWorkerCommand)
_RSS_WORKER_RESPONSE_ADAPTER: TypeAdapter[_RssWorkerResponse] = TypeAdapter(_RssWorkerResponse)
_RSS_COORDINATOR_RESPONSE_ADAPTER: TypeAdapter[_RssCoordinatorResponse] = TypeAdapter(
    _RssCoordinatorResponse
)
_RSS_PROTOCOL_DIGEST: _RssProtocolDigest = (
    "75099e0cc4aad8f446b36a66e89260e9dceeb30177a15230b07011895d39e98e"
)
_RSS_MAX_WIRE_BYTES: _RssWireByteCount = 1_048_576
_RSS_JOB_TIMEOUT_SECONDS: _RssTimeoutSeconds = 600.0
_RSS_REAP_TIMEOUT_SECONDS: _RssTimeoutSeconds = 10.0
_RSS_THREAD_ENVIRONMENT = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
)
_RSS_LIFECYCLE_ACTIONS: tuple[_RssLifecycleAction, ...] = (
    "process_start",
    "command_send",
    "response_poll",
    "response_receive",
    "response_decode",
    "process_join",
    "exit_status",
    "trailing_eof_receive",
    "shutdown_send",
    "shutdown_receive",
    "shutdown_decode",
    "shutdown_join",
    "shutdown_exit_status",
    "shutdown_trailing_eof_receive",
)
_RSS_CLEANUP_ACTIONS: tuple[_RssCleanupAction, ...] = (
    "child_terminate",
    "child_reap_join",
    "child_kill",
    "child_kill_join",
    "child_process_close",
    "child_command_receive_close",
    "child_command_send_close",
    "child_evidence_receive_close",
    "child_evidence_send_close",
    "coordinator_terminate",
    "coordinator_reap_join",
    "coordinator_kill",
    "coordinator_kill_join",
    "coordinator_process_close",
    "coordinator_command_receive_close",
    "coordinator_command_send_close",
    "coordinator_response_receive_close",
    "coordinator_response_send_close",
)
_RSS_POST_REAL_CLOSE_ACTIONS: tuple[_RssCleanupAction, ...] = (
    "child_process_close",
    "child_command_receive_close",
    "child_command_send_close",
    "child_evidence_receive_close",
    "child_evidence_send_close",
    "coordinator_process_close",
    "coordinator_command_receive_close",
    "coordinator_command_send_close",
    "coordinator_response_receive_close",
    "coordinator_response_send_close",
)
_RSS_JOIN_LIFECYCLE_ACTIONS: tuple[_RssLifecycleAction, ...] = (
    "process_join",
    "exit_status",
    "shutdown_join",
    "shutdown_exit_status",
)


class _RssInjectedFault(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    action: _RssLifecycleAction | _RssCleanupAction
    timing: _RssFaultTiming
    exception_kind: _RssInjectedExceptionKind


class _RssFaultPlan(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    faults: tuple[_RssInjectedFault, ...] = ()


class _RssWorkerLaunchOptions(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    behavior: _RssWorkerBehavior = "canonical"
    timeout_seconds: _RssTimeoutSeconds = _RSS_JOB_TIMEOUT_SECONDS
    fault_plan: _RssFaultPlan = Field(default_factory=_RssFaultPlan)


class _RssCoordinatorEntrypointOptions(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    worker_launch_options: _RssWorkerLaunchOptions = Field(default_factory=_RssWorkerLaunchOptions)
    shutdown_fault_plan: _RssFaultPlan = Field(default_factory=_RssFaultPlan)


class _RssCoordinatorHarnessOptions(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    fault_plan: _RssFaultPlan = Field(default_factory=_RssFaultPlan)


class _RssLifecycleController:
    __slots__ = ("_consumed", "_faults")

    def __init__(self, plan: _RssFaultPlan | None = None) -> None:
        self._faults = () if plan is None else plan.faults
        self._consumed: set[int] = set()

    def before(self, action: _RssLifecycleAction | _RssCleanupAction) -> None:
        self._raise_if_planned(action, "before")

    def after(self, action: _RssLifecycleAction | _RssCleanupAction) -> None:
        self._raise_if_planned(action, "after")

    def _raise_if_planned(
        self,
        action: _RssLifecycleAction | _RssCleanupAction,
        timing: _RssFaultTiming,
    ) -> None:
        for index, fault in enumerate(self._faults):
            if index in self._consumed:
                continue
            if fault.action != action or fault.timing != timing:
                continue
            self._consumed.add(index)
            if fault.exception_kind == "oserror":
                raise OSError(f"injected Packet2B RSS {timing} {action} failure")
            raise KeyboardInterrupt(f"injected Packet2B RSS {timing} {action} failure")

    def run[ResultT](
        self,
        action: _RssLifecycleAction,
        operation: Callable[[], ResultT],
    ) -> ResultT:
        self.before(action)
        result = operation()
        self.after(action)
        return result


class _RssCleanupCollector:
    __slots__ = ("_controller", "_secondary_failures")

    def __init__(self, controller: _RssLifecycleController) -> None:
        self._controller = controller
        self._secondary_failures: list[_RssCleanupSecondaryFailure] = []

    @property
    def secondary_failures(self) -> tuple[_RssCleanupSecondaryFailure, ...]:
        return tuple(self._secondary_failures)

    def attempt(
        self,
        action: _RssCleanupAction,
        operation: Callable[[], None],
    ) -> bool:
        operation_completed = False
        try:
            self._controller.before(action)
            operation()
            operation_completed = True
            self._controller.after(action)
        except (OSError, KeyboardInterrupt) as error:
            exception_kind: _RssInjectedExceptionKind = (
                "oserror" if isinstance(error, OSError) else "keyboard_interrupt"
            )
            self._secondary_failures.append(
                _RssCleanupSecondaryFailure(
                    action=action,
                    exception_kind=exception_kind,
                )
            )
        return operation_completed


def _close_rss_connection_with_cleanup(
    cleanup: _RssCleanupCollector,
    action: _RssCleanupAction,
    connection: Connection,
) -> None:
    cleanup.attempt(action, lambda: _close_rss_connection(connection))
    if not connection.closed:
        cleanup.attempt(action, lambda: _close_rss_connection(connection))


def _close_rss_process_with_cleanup(
    cleanup: _RssCleanupCollector,
    action: _RssCleanupAction,
    process: BaseProcess,
) -> None:
    cleanup.attempt(action, process.close)
    try:
        process.is_alive()
    except ValueError:
        return
    cleanup.attempt(action, process.close)


class _RssResourceObserver:
    __slots__ = ("connections", "process")

    def __init__(self) -> None:
        self.process: BaseProcess | None = None
        self.connections: tuple[Connection, ...] = ()

    def observe(
        self,
        process: BaseProcess,
        connections: tuple[Connection, Connection, Connection, Connection],
    ) -> None:
        self.process = process
        self.connections = connections


class _RssCoordinatorOwnedResources(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    process: BaseProcess
    command_receiving: Connection
    command_sending: Connection
    response_receiving: Connection
    response_sending: Connection


def _hidden_history_digest(
    owner: _HiddenHistory,
    variant: _RssVariant,
) -> Sha256Digest:
    digest = sha256()
    if variant in ("stacked", "bytes"):
        if isinstance(owner, list):
            raise TypeError("stacked and bytes histories require one backing owner")
        digest.update(memoryview(owner).cast("B"))
    else:
        if not isinstance(owner, list):
            raise TypeError("cache history requires an ordered array container")
        for field in owner:
            digest.update(memoryview(field).cast("B"))
    return digest.hexdigest()


def _hidden_history_length(
    owner: _HiddenHistory,
    variant: _RssVariant,
) -> G2HistoricalByteCount:
    if variant == "stacked":
        if not isinstance(owner, np.ndarray):
            raise TypeError("stacked history requires an ndarray")
        return owner.nbytes
    if variant == "bytes":
        if not isinstance(owner, bytes):
            raise TypeError("immutable history requires bytes")
        return len(owner)
    if not isinstance(owner, list):
        raise TypeError("cache history requires an ordered array container")
    return sum(field.nbytes for field in owner)


def _allocate_hidden_history(
    variant: _RssVariant,
    step_count: IntegrationStepCount,
) -> _HiddenHistory | None:
    if variant == "baseline":
        return None
    field_shape = (3, 24, 24, 24)
    if variant == "stacked":
        stacked = np.empty((step_count + 1, *field_shape), dtype=np.dtype("<c16"), order="C")
        stacked.view(np.uint8).fill(1)
        return stacked
    hidden_bytes = (step_count + 1) * 3 * 24**3 * 16
    if variant == "bytes":
        return b"\x01" * hidden_bytes
    cache = [
        np.empty(field_shape, dtype=np.dtype("<c16"), order="C") for _index in range(step_count + 1)
    ]
    for field in cache:
        field.view(np.uint8).fill(1)
    return cache


def _rss_scientific_evidence(
    result: G2CalibrationAdjointResult,
) -> _RssScientificEvidence:
    return _RssScientificEvidence(
        terminal_state_sha256=sha256(result.terminal_state.to_bytes()).hexdigest(),
        terminal_covector_sha256=sha256(result.terminal_covector.to_bytes()).hexdigest(),
        initial_covector_sha256=sha256(result.initial_covector.to_bytes()).hexdigest(),
        objective_sha256=sha256(result.objective.model_dump_json().encode("utf-8")).hexdigest(),
        objective_binary64_sha256=sha256(
            struct.pack(">d", result.objective.terminal_enstrophy)
        ).hexdigest(),
        reverse_step_sha256=tuple(
            sha256(item.model_dump_json().encode("utf-8")).hexdigest()
            for item in result.reverse_steps
        ),
        checkpoint_sha256=tuple(
            checkpoint.sha256 for checkpoint in result.checkpoint_manifest.checkpoints
        ),
        operation_trace_sha256=sha256(
            result.operation_trace.model_dump_json().encode("utf-8")
        ).hexdigest(),
        observed_forward_fft=result.operation_trace.transforms.observed_forward_fft,
        observed_inverse_fft=result.operation_trace.transforms.observed_inverse_fft,
        forward_steps=result.operation_trace.forward_steps,
        regenerated_steps=result.operation_trace.regenerated_steps,
        reverse_steps=result.operation_trace.reverse_steps,
        allocations_sha256=sha256(
            result.operation_trace.allocations.model_dump_json().encode("utf-8")
        ).hexdigest(),
        storage=result.storage,
    )


def _compute_rss_measurement(request: _RssChildRequest) -> _RssChildEvidence:
    if sys.platform != "linux" or not Path("/proc/self/status").is_file():
        raise RuntimeError("Packet2B RSS oracle requires Linux /proc")
    page_size = os.sysconf("SC_PAGE_SIZE")
    if not isinstance(page_size, int) or page_size <= 0:
        raise RuntimeError("Packet2B RSS oracle requires a positive page size")
    required_thread_environment = (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    )
    if any(os.environ.get(name) != "1" for name in required_thread_environment):
        raise RuntimeError("Packet2B RSS child requires the frozen one-thread environment")
    config = _integration_config(
        grid_size=24,
        step_count=request.step_count,
        time_step=0.0001,
    )
    state = _n24_role_field(config, 2026090401)
    tangent = _n24_role_field(config, 2026090402)
    probe = _n24_role_field(config, 2026090403)
    if (
        sha256(state.tobytes(order="C")).hexdigest()
        != "5c4c799a50c4387dda15809a7890bf48d917d72b0e5b45aa547785a678017c9a"
        or sha256(tangent.tobytes(order="C")).hexdigest()
        != "496ab13b4bacf74800bde1821d3e3d7aeda05eec066c7545045305366e0ae8f1"
        or sha256(probe.tobytes(order="C")).hexdigest()
        != "55058b9c2ad7b96e36d395047aefca88593d6ccdfc6d8259858b463393ca1654"
    ):
        raise ValueError("Packet2B RSS fixtures differ from their independent identities")
    del tangent
    hidden = _allocate_hidden_history(request.variant, request.step_count)
    expected_hidden_bytes = 0 if hidden is None else (request.step_count + 1) * 3 * 24**3 * 16
    hidden_digest = None if hidden is None else _hidden_history_digest(hidden, request.variant)
    hidden_identity = None if hidden is None else id(hidden)
    hidden_member_identities = (
        () if not isinstance(hidden, list) else tuple(id(member) for member in hidden)
    )
    barrier_count = 0

    def require_hidden_history_at_barrier(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
        registry: evaluator._LiveBackingRegistry,
    ) -> None:
        nonlocal barrier_count
        del adapter, schedule
        if registry.cardinality <= 0:
            raise AssertionError("registry barrier must occur during the live evaluator call")
        barrier_count += 1
        if hidden is None:
            if request.variant != "baseline":
                raise AssertionError("mutant history disappeared before the in-call barrier")
            return
        if id(hidden) != hidden_identity:
            raise AssertionError("mutant history owner identity changed")
        if isinstance(hidden, list) and tuple(id(member) for member in hidden) != (
            hidden_member_identities
        ):
            raise AssertionError("mutant cache member identity changed")
        if _hidden_history_length(hidden, request.variant) != expected_hidden_bytes:
            raise AssertionError("mutant history byte length changed")
        if _hidden_history_digest(hidden, request.variant) != hidden_digest:
            raise AssertionError("mutant history bytes changed")

    evaluator._checkpoint_registry_barrier = require_hidden_history_at_barrier
    adjoint_request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="rss_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="rss_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=request.checkpoint_stride,
        ),
        scratch_directory=request.scratch_directory,
    )
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, adjoint_request)
        references = context.observed_array_references
    if not isinstance(result, G2CalibrationAdjointResult):
        raise AssertionError("RSS calibration request returned the wrong result variant")
    gc.collect()
    if any(reference() is not None for reference in references):
        raise AssertionError("registry-observed evaluator array survived successful return")
    if barrier_count != 1:
        raise AssertionError("RSS child did not cross the exact in-call registry barrier")
    if hidden is not None:
        if id(hidden) != hidden_identity:
            raise AssertionError("mutant history owner identity changed after evaluation")
        if isinstance(hidden, list) and tuple(id(member) for member in hidden) != (
            hidden_member_identities
        ):
            raise AssertionError("mutant cache member identity changed after evaluation")
        if _hidden_history_length(hidden, request.variant) != expected_hidden_bytes:
            raise AssertionError("mutant history length changed after evaluation")
        if _hidden_history_digest(hidden, request.variant) != hidden_digest:
            raise AssertionError("mutant history digest changed after evaluation")
    peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if not isinstance(peak_rss, int) or peak_rss <= 0:
        raise RuntimeError("Packet2B RSS oracle did not obtain Linux KiB ru_maxrss")
    evidence = _RssChildEvidence(
        variant=request.variant,
        peak_rss_kib=peak_rss,
        hidden_history_bytes=expected_hidden_bytes,
        hidden_history_sha256=hidden_digest,
        barrier_count=barrier_count,
        scientific=_rss_scientific_evidence(result),
    )
    return evidence


def _require_rss_thread_environment() -> None:
    if any(os.environ.get(name) != "1" for name in _RSS_THREAD_ENVIRONMENT):
        raise RuntimeError("Packet2B RSS process requires the frozen one-thread environment")


def _rss_wire_bytes(message: BaseModel) -> bytes:
    raw = message.model_dump_json().encode("utf-8")
    if not raw or len(raw) > _RSS_MAX_WIRE_BYTES:
        raise ValueError("Packet2B RSS wire record has an invalid byte length")
    return raw


def _decode_rss_coordinator_command(raw: bytes) -> _RssCoordinatorCommand:
    command = _RSS_COORDINATOR_COMMAND_ADAPTER.validate_json(raw, strict=True)
    if _rss_wire_bytes(command) != raw:
        raise ValueError("Packet2B RSS coordinator command is not canonical JSON")
    return command


def _decode_rss_worker_command(raw: bytes) -> _RssWorkerCommand:
    command = _RSS_WORKER_COMMAND_ADAPTER.validate_json(raw, strict=True)
    if _rss_wire_bytes(command) != raw:
        raise ValueError("Packet2B RSS worker command is not canonical JSON")
    return command


def _decode_rss_worker_response(raw: bytes) -> _RssWorkerResponse:
    response = _RSS_WORKER_RESPONSE_ADAPTER.validate_json(raw, strict=True)
    if _rss_wire_bytes(response) != raw:
        raise ValueError("Packet2B RSS worker response is not canonical JSON")
    return response


def _decode_rss_coordinator_response(raw: bytes) -> _RssCoordinatorResponse:
    response = _RSS_COORDINATOR_RESPONSE_ADAPTER.validate_json(raw, strict=True)
    if _rss_wire_bytes(response) != raw:
        raise ValueError("Packet2B RSS coordinator response is not canonical JSON")
    return response


def _send_rss_wire(connection: Connection, message: BaseModel) -> None:
    connection.send_bytes(_rss_wire_bytes(message))


def _require_rss_response_poll(connection: Connection, deadline: float) -> None:
    remaining = deadline - time.monotonic()
    if remaining <= 0.0 or not connection.poll(remaining):
        raise TimeoutError("Packet2B RSS bounded receive timed out")


def _receive_rss_wire(connection: Connection, deadline: float) -> bytes:
    _require_rss_response_poll(connection, deadline)
    return connection.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)


def _close_rss_connection(connection: Connection) -> None:
    if not connection.closed:
        connection.close()


def _reap_rss_process(process: BaseProcess) -> None:
    if process.is_alive():
        process.terminate()
        process.join(_RSS_REAP_TIMEOUT_SECONDS)
    if process.is_alive():
        process.kill()
        process.join(_RSS_REAP_TIMEOUT_SECONDS)


type _RssLaunchFailureReason = (
    _RssProcessStartReason
    | _RssCleanupReason
    | _RssLauncherFailureObservation
    | _RssWorkerProbeFailure
    | _RssWorkerMeasurementFailure
)


class _RssLaunchFailure(RuntimeError):
    def __init__(
        self,
        reason: _RssLaunchFailureReason,
        launcher_rss_kib: G2ResidentSetSizeKiB,
        secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = (),
    ) -> None:
        super().__init__(
            f"Packet2B RSS worker launch failed: {reason.failure_phase}/{reason.failure_code}"
        )
        self.reason = reason
        self.launcher_rss_kib = launcher_rss_kib
        self.secondary_failures = secondary_failures

    @property
    def phase(self) -> _RssFailurePhase:
        return self.reason.failure_phase

    @property
    def code(self) -> _RssFailureCode:
        return self.reason.failure_code

    @property
    def worker_pid(self) -> _RssProcessId | None:
        if isinstance(self.reason, (_RssProcessStartReason, _RssCleanupReason)):
            return None
        return self.reason.worker_pid

    def attach_secondary_failures(
        self,
        secondary_failures: tuple[_RssCleanupSecondaryFailure, ...],
    ) -> None:
        self.secondary_failures = secondary_failures


class _RssParentLifecycleFailure(RuntimeError):
    def __init__(
        self,
        phase: Literal["worker_receive", "worker_exit", "trailing_ipc", "cleanup"],
        code: Literal[
            "timeout",
            "missing_evidence",
            "invalid_evidence",
            "nonzero_exit",
            "trailing_evidence",
            "cleanup_failure",
        ],
        secondary_failures: tuple[_RssCleanupSecondaryFailure, ...] = (),
        reported_shutdown_failure: _RssShutdownFailure | None = None,
    ) -> None:
        _RssLauncherFailureObservation(
            worker_pid=1,
            failure_phase=phase,
            failure_code=code,
        )
        super().__init__(f"Packet2B RSS parent lifecycle failed: {phase}/{code}")
        self.phase = phase
        self.code = code
        self.secondary_failures = secondary_failures
        self.reported_shutdown_failure = reported_shutdown_failure

    def attach_secondary_failures(
        self,
        secondary_failures: tuple[_RssCleanupSecondaryFailure, ...],
    ) -> None:
        self.secondary_failures += secondary_failures


def _rss_launcher_failure(
    phase: Literal["worker_receive", "worker_exit", "trailing_ipc", "cleanup"],
    code: Literal[
        "timeout",
        "missing_evidence",
        "invalid_evidence",
        "nonzero_exit",
        "trailing_evidence",
        "cleanup_failure",
    ],
    launcher_rss_kib: G2ResidentSetSizeKiB,
    worker_pid: _RssProcessId,
) -> _RssLaunchFailure:
    return _RssLaunchFailure(
        _RssLauncherFailureObservation(
            worker_pid=worker_pid,
            failure_phase=phase,
            failure_code=code,
        ),
        launcher_rss_kib,
    )


def _bind_rss_worker_response(
    command: _RssWorkerCommand,
    response: _RssWorkerResponse,
    worker_pid: _RssProcessId,
    coordinator_pid: _RssProcessId,
    launcher_rss_kib: G2ResidentSetSizeKiB,
) -> _RssWorkerProbeSuccess | _RssWorkerMeasurementSuccess:
    if isinstance(response, _RssProtocolFailure):
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if response.worker_pid != worker_pid:
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if response.worker_ppid != coordinator_pid or response.worker_start_method != "spawn":
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if response.protocol_digest != _RSS_PROTOCOL_DIGEST:
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if response.job_identity != command.job_identity:
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if isinstance(command, _RssProbeCommand):
        if isinstance(response, _RssWorkerProbeSuccess):
            return response
        if isinstance(response, _RssWorkerProbeFailure):
            raise _RssLaunchFailure(response, launcher_rss_kib)
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if not isinstance(response, (_RssWorkerMeasurementSuccess, _RssWorkerMeasurementFailure)):
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if response.variant != command.variant:
        raise _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if isinstance(response, _RssWorkerMeasurementFailure):
        raise _RssLaunchFailure(response, launcher_rss_kib)
    return response


def _accept_rss_coordinator_command(
    raw: bytes,
    expected_kind: Literal[
        "readiness_command",
        "probe_command",
        "measurement_command",
        "shutdown_command",
    ],
    lifecycle_state: Literal["initial", "ordinary", "teardown"],
) -> _RssCoordinatorCommand:
    command = _decode_rss_coordinator_command(raw)
    if command.message_kind != expected_kind:
        raise ValueError("Packet2B RSS coordinator command does not match the requested operation")
    if isinstance(command, _RssReadinessCommand) and lifecycle_state != "initial":
        raise ValueError("Packet2B RSS readiness is accepted only in the initial state")
    if isinstance(command, _RssShutdownCommand) and lifecycle_state != "teardown":
        raise ValueError("Packet2B RSS shutdown is accepted only during teardown")
    if isinstance(command, (_RssProbeCommand, _RssMeasurementCommand)) and lifecycle_state != (
        "ordinary"
    ):
        raise ValueError("Packet2B RSS work is accepted only in the ordinary state")
    return command


def _accept_rss_worker_command(
    raw: bytes,
    expected_kind: Literal["probe_command", "measurement_command"],
) -> _RssWorkerCommand:
    command = _decode_rss_worker_command(raw)
    if command.message_kind != expected_kind:
        raise ValueError("Packet2B RSS worker command does not match the launched job")
    return command


def _require_rss_reported_worker_identity(
    worker: _RssWorkerProbeFailure | _RssWorkerMeasurementFailure,
    coordinator_pid: _RssProcessId,
) -> None:
    if worker.worker_ppid != coordinator_pid:
        raise ValueError("Packet2B RSS reported worker parent identity changed")
    if worker.worker_start_method != "spawn":
        raise ValueError("Packet2B RSS reported worker start method changed")
    if worker.protocol_digest != _RSS_PROTOCOL_DIGEST:
        raise ValueError("Packet2B RSS reported worker protocol digest changed")


def _bind_rss_coordinator_response(
    command: _RssCoordinatorCommand,
    response: _RssCoordinatorResponse,
    coordinator_pid: _RssProcessId,
    coordinator_ppid: _RssProcessId,
) -> _RssCoordinatorResponse:
    if response.protocol_digest != _RSS_PROTOCOL_DIGEST:
        raise ValueError("Packet2B RSS coordinator protocol digest changed")
    if isinstance(command, _RssReadinessCommand):
        if not isinstance(response, (_RssReadinessSuccess, _RssReadinessFailure)):
            raise ValueError("Packet2B RSS readiness received the wrong response role")
        if response.coordinator_pid != coordinator_pid:
            raise ValueError("Packet2B RSS readiness coordinator identity changed")
        if isinstance(response, _RssReadinessSuccess) and (
            response.coordinator_ppid != coordinator_ppid
            or response.coordinator_start_method != "spawn"
        ):
            raise ValueError("Packet2B RSS readiness launcher provenance changed")
        return response
    if isinstance(command, _RssShutdownCommand):
        if not isinstance(response, (_RssShutdownSuccess, _RssShutdownFailure)):
            raise ValueError("Packet2B RSS shutdown received the wrong response role")
        if response.coordinator_pid != coordinator_pid:
            raise ValueError("Packet2B RSS shutdown coordinator identity changed")
        return response
    if isinstance(command, _RssProbeCommand):
        if not isinstance(
            response,
            (_RssBrokerProbeSuccess, _RssProbeStartFailure, _RssProbeWorkerFailure),
        ):
            raise ValueError("Packet2B RSS probe received the wrong response role")
        if response.coordinator_pid != coordinator_pid or response.job_identity != (
            command.job_identity
        ):
            raise ValueError("Packet2B RSS probe response correlation changed")
        if isinstance(response, _RssBrokerProbeSuccess):
            if response.worker.job_identity != command.job_identity:
                raise ValueError("Packet2B RSS probe worker job identity changed")
            if response.worker.worker_ppid != coordinator_pid:
                raise ValueError("Packet2B RSS probe worker parent identity changed")
            return response
        if isinstance(response, _RssProbeWorkerFailure) and isinstance(
            response.detail, _RssWorkerProbeFailure
        ):
            if response.detail.job_identity != command.job_identity:
                raise ValueError("Packet2B RSS reported probe job identity changed")
            _require_rss_reported_worker_identity(response.detail, coordinator_pid)
        return response
    if not isinstance(
        response,
        (_RssMeasurementSuccess, _RssMeasurementStartFailure, _RssMeasurementWorkerFailure),
    ):
        raise ValueError("Packet2B RSS measurement received the wrong response role")
    if response.coordinator_pid != coordinator_pid or response.job_identity != (
        command.job_identity
    ):
        raise ValueError("Packet2B RSS measurement response correlation changed")
    if isinstance(response, _RssMeasurementSuccess):
        if response.worker.job_identity != command.job_identity:
            raise ValueError("Packet2B RSS measurement worker job identity changed")
        if response.worker.variant != command.variant:
            raise ValueError("Packet2B RSS measurement worker variant changed")
        if response.worker.worker_ppid != coordinator_pid:
            raise ValueError("Packet2B RSS measurement worker parent identity changed")
        return response
    if response.variant != command.variant:
        raise ValueError("Packet2B RSS measurement variant changed")
    if isinstance(response, _RssMeasurementWorkerFailure) and isinstance(
        response.detail, _RssWorkerMeasurementFailure
    ):
        if response.detail.job_identity != command.job_identity:
            raise ValueError("Packet2B RSS reported measurement job identity changed")
        if response.detail.variant != command.variant:
            raise ValueError("Packet2B RSS reported measurement variant changed")
        _require_rss_reported_worker_identity(response.detail, coordinator_pid)
    return response


def _accept_rss_worker_response(
    raw: bytes,
    expected_kind: Literal[
        "worker_probe_success",
        "worker_measurement_success",
        "protocol_failure",
        "worker_probe_failure",
        "worker_measurement_failure",
    ],
    command: _RssWorkerCommand,
    worker_pid: _RssProcessId,
    coordinator_pid: _RssProcessId,
) -> _RssWorkerResponse:
    response = _decode_rss_worker_response(raw)
    if response.message_kind != expected_kind:
        raise ValueError("Packet2B RSS worker response role changed")
    if isinstance(response, _RssProtocolFailure):
        if response.receiving_role != "worker":
            raise ValueError("Packet2B RSS worker protocol failure role changed")
        return response
    try:
        bound = _bind_rss_worker_response(
            command,
            response,
            worker_pid,
            coordinator_pid,
            1,
        )
    except _RssLaunchFailure as error:
        if error.reason is response:
            return response
        raise ValueError("Packet2B RSS worker response failed correlation") from error
    return bound


def _accept_rss_coordinator_response(
    raw: bytes,
    expected_kind: Literal[
        "coordinator_readiness_success",
        "coordinator_probe_success",
        "coordinator_measurement_success",
        "coordinator_shutdown_success",
        "protocol_failure",
        "coordinator_readiness_failure",
        "coordinator_probe_start_failure",
        "coordinator_measurement_start_failure",
        "coordinator_probe_worker_failure",
        "coordinator_measurement_worker_failure",
        "coordinator_shutdown_failure",
    ],
    command: _RssCoordinatorCommand,
    coordinator_pid: _RssProcessId,
    coordinator_ppid: _RssProcessId,
) -> _RssCoordinatorResponse:
    response = _decode_rss_coordinator_response(raw)
    if response.message_kind != expected_kind:
        raise ValueError("Packet2B RSS coordinator response role changed")
    if isinstance(response, _RssProtocolFailure):
        if response.receiving_role != "coordinator":
            raise ValueError("Packet2B RSS coordinator protocol failure role changed")
        return response
    return _bind_rss_coordinator_response(
        command,
        response,
        coordinator_pid,
        coordinator_ppid,
    )


def _rss_probe_success(command: _RssProbeCommand) -> _RssWorkerProbeSuccess:
    return _RssWorkerProbeSuccess(
        job_identity=command.job_identity,
        worker_pid=os.getpid(),
        worker_ppid=os.getppid(),
        worker_start_method="spawn",
        entry_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )


def _rss_exit_immediately() -> None:
    return


def _rss_worker_entrypoint(
    command_receiving: Connection,
    evidence_sending: Connection,
    behavior: _RssWorkerBehavior = "canonical",
) -> None:
    try:
        try:
            raw_command = command_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
            command = _decode_rss_worker_command(raw_command)
        except (EOFError, OSError, ValueError, ValidationError):
            _send_rss_wire(
                evidence_sending,
                _RssProtocolFailure(
                    receiving_role="worker",
                    protocol_digest=_RSS_PROTOCOL_DIGEST,
                ),
            )
            return
        finally:
            _close_rss_connection(command_receiving)

        try:
            _require_rss_thread_environment()
        except RuntimeError:
            if isinstance(command, _RssProbeCommand):
                failure: _RssWorkerResponse = _RssWorkerProbeFailure(
                    job_identity=command.job_identity,
                    worker_pid=os.getpid(),
                    worker_ppid=os.getppid(),
                    worker_start_method="spawn",
                    protocol_digest=_RSS_PROTOCOL_DIGEST,
                )
            else:
                failure = _RssWorkerMeasurementFailure(
                    job_identity=command.job_identity,
                    variant=command.variant,
                    failure_phase="environment_validation",
                    failure_code="environment_failure",
                    worker_pid=os.getpid(),
                    worker_ppid=os.getppid(),
                    worker_start_method="spawn",
                    protocol_digest=_RSS_PROTOCOL_DIGEST,
                )
            _send_rss_wire(
                evidence_sending,
                failure,
            )
            return
        if behavior == "timeout":
            time.sleep(_RSS_JOB_TIMEOUT_SECONDS)
        if behavior == "missing_record":
            return
        if behavior == "eof_while_alive":
            _close_rss_connection(evidence_sending)
            time.sleep(_RSS_JOB_TIMEOUT_SECONDS)
        if behavior == "signal_exit":
            os.kill(os.getpid(), signal.SIGTERM)
        worker_pid = os.getpid()
        worker_ppid = os.getppid()
        if multiprocessing.get_start_method() != "spawn":
            raise RuntimeError("Packet2B RSS worker did not use spawn")
        if isinstance(command, _RssProbeCommand):
            probe_success = _rss_probe_success(command)
            if behavior == "oversized_response":
                evidence_sending.send_bytes(b"x" * (_RSS_MAX_WIRE_BYTES + 1))
                return
            if behavior == "invalid_response":
                evidence_sending.send_bytes(b"not-canonical-json")
                return
            if behavior in ("wrong_job_identity", "wrong_pid", "wrong_ppid"):
                probe_success = _RssWorkerProbeSuccess(
                    job_identity=(
                        "substituted_probe_identity"
                        if behavior == "wrong_job_identity"
                        else command.job_identity
                    ),
                    worker_pid=worker_pid + 1 if behavior == "wrong_pid" else worker_pid,
                    worker_ppid=worker_ppid + 1 if behavior == "wrong_ppid" else worker_ppid,
                    worker_start_method="spawn",
                    entry_rss_kib=probe_success.entry_rss_kib,
                    protocol_digest=_RSS_PROTOCOL_DIGEST,
                )
            if behavior == "wrong_role":
                _send_rss_wire(
                    evidence_sending,
                    _RssWorkerMeasurementFailure(
                        job_identity=command.job_identity,
                        variant="baseline",
                        failure_phase="environment_validation",
                        failure_code="environment_failure",
                        worker_pid=worker_pid,
                        worker_ppid=worker_ppid,
                        worker_start_method="spawn",
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    ),
                )
                return
            if behavior == "worker_failure":
                _send_rss_wire(
                    evidence_sending,
                    _RssWorkerProbeFailure(
                        job_identity=command.job_identity,
                        worker_pid=worker_pid,
                        worker_ppid=worker_ppid,
                        worker_start_method="spawn",
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    ),
                )
                return
            _send_rss_wire(evidence_sending, probe_success)
            if behavior == "two_records":
                _send_rss_wire(evidence_sending, probe_success)
            if behavior == "bytes_after_record":
                evidence_sending.send_bytes(b"trailing-noncanonical-bytes")
            if behavior == "nonzero_after_record":
                raise RuntimeError("injected Packet2B nonzero worker exit")
            return

        request = _RssChildRequest(
            step_count=command.step_count,
            checkpoint_stride=command.checkpoint_stride,
            variant=command.variant,
            scratch_directory=command.scratch_directory,
        )
        try:
            evidence = _compute_rss_measurement(request)
        except Exception:
            _send_rss_wire(
                evidence_sending,
                _RssWorkerMeasurementFailure(
                    job_identity=command.job_identity,
                    variant=command.variant,
                    failure_phase="measurement_execution",
                    failure_code="invalid_evidence",
                    worker_pid=worker_pid,
                    worker_ppid=worker_ppid,
                    worker_start_method="spawn",
                    protocol_digest=_RSS_PROTOCOL_DIGEST,
                ),
            )
            return
        _send_rss_wire(
            evidence_sending,
            _RssWorkerMeasurementSuccess(
                job_identity=(
                    "substituted_measurement_identity"
                    if behavior == "wrong_job_identity"
                    else command.job_identity
                ),
                variant=(
                    "stacked"
                    if behavior == "wrong_variant" and evidence.variant == "baseline"
                    else evidence.variant
                ),
                worker_pid=worker_pid,
                worker_ppid=worker_ppid,
                worker_start_method="spawn",
                peak_rss_kib=evidence.peak_rss_kib,
                hidden_history_bytes=evidence.hidden_history_bytes,
                hidden_history_sha256=evidence.hidden_history_sha256,
                barrier_count=evidence.barrier_count,
                scientific=evidence.scientific,
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            ),
        )
    finally:
        _close_rss_connection(command_receiving)
        _close_rss_connection(evidence_sending)


def _rss_launcher_injected_failure(
    action: _RssLifecycleAction,
    launcher_rss_kib: G2ResidentSetSizeKiB,
    process: BaseProcess,
    started: bool,
) -> _RssLaunchFailure:
    worker_pid = process.pid
    if action == "process_start" and not started:
        return _RssLaunchFailure(_RssProcessStartReason(), launcher_rss_kib)
    if worker_pid is None or worker_pid <= 0:
        return _RssLaunchFailure(_RssProcessStartReason(), launcher_rss_kib)
    if action == "process_start":
        return _rss_launcher_failure(
            "cleanup",
            "cleanup_failure",
            launcher_rss_kib,
            worker_pid,
        )
    if action == "command_send":
        return _rss_launcher_failure(
            "worker_receive",
            "missing_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if action in ("response_poll", "response_receive", "response_decode"):
        return _rss_launcher_failure(
            "worker_receive",
            "invalid_evidence",
            launcher_rss_kib,
            worker_pid,
        )
    if action == "process_join":
        return _rss_launcher_failure(
            "worker_exit",
            "timeout",
            launcher_rss_kib,
            worker_pid,
        )
    if action == "exit_status":
        return _rss_launcher_failure(
            "worker_exit",
            "nonzero_exit",
            launcher_rss_kib,
            worker_pid,
        )
    return _rss_launcher_failure(
        "trailing_ipc",
        "trailing_evidence",
        launcher_rss_kib,
        worker_pid,
    )


def _launch_rss_worker(
    process_context: multiprocessing.context.SpawnContext,
    raw_command: bytes,
    options: _RssWorkerLaunchOptions | None = None,
    observer: _RssResourceObserver | None = None,
) -> tuple[G2ResidentSetSizeKiB, _RssWorkerResponse]:
    launch_options = _RssWorkerLaunchOptions() if options is None else options
    controller = _RssLifecycleController(launch_options.fault_plan)
    try:
        expected_command: _RssWorkerCommand | None = _decode_rss_worker_command(raw_command)
    except (ValueError, ValidationError):
        expected_command = None
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    evidence_receiving, evidence_sending = process_context.Pipe(duplex=False)
    process = process_context.Process(
        target=_rss_worker_entrypoint,
        args=(command_receiving, evidence_sending, launch_options.behavior),
    )
    if observer is not None:
        observer.observe(
            process,
            (
                command_receiving,
                command_sending,
                evidence_receiving,
                evidence_sending,
            ),
        )
    started = False
    worker_pid: _RssProcessId | None = None
    launcher_rss: G2ResidentSetSizeKiB = 0
    primary: _RssLaunchFailure | None = None
    completed: tuple[G2ResidentSetSizeKiB, _RssWorkerResponse] | None = None
    cleanup = _RssCleanupCollector(controller)
    try:
        deadline = time.monotonic() + launch_options.timeout_seconds
        try:
            controller.before("process_start")
        except BaseException as error:
            launcher_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            raise _rss_launcher_injected_failure(
                "process_start",
                launcher_rss,
                process,
                started,
            ) from error
        try:
            launcher_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            process.start()
            started = True
            controller.after("process_start")
        except BaseException as error:
            raise _rss_launcher_injected_failure(
                "process_start",
                launcher_rss,
                process,
                started,
            ) from error
        worker_pid = process.pid
        if worker_pid is None or worker_pid <= 0:
            raise _RssLaunchFailure(
                _RssProcessStartReason(),
                launcher_rss,
            )
        cleanup.attempt(
            "child_command_receive_close",
            lambda: _close_rss_connection(command_receiving),
        )
        cleanup.attempt(
            "child_evidence_send_close",
            lambda: _close_rss_connection(evidence_sending),
        )
        if cleanup.secondary_failures:
            raise _rss_launcher_failure(
                "cleanup",
                "cleanup_failure",
                launcher_rss,
                worker_pid,
            )
        if not raw_command or len(raw_command) > _RSS_MAX_WIRE_BYTES:
            raise _rss_launcher_failure(
                "worker_receive",
                "invalid_evidence",
                launcher_rss,
                worker_pid,
            )
        try:
            controller.run(
                "command_send",
                lambda: command_sending.send_bytes(raw_command),
            )
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "command_send",
                launcher_rss,
                process,
                started,
            ) from error
        cleanup.attempt(
            "child_command_send_close",
            lambda: _close_rss_connection(command_sending),
        )
        if cleanup.secondary_failures:
            raise _rss_launcher_failure(
                "cleanup",
                "cleanup_failure",
                launcher_rss,
                worker_pid,
            )

        def poll_for_response() -> None:
            remaining = deadline - time.monotonic()
            if remaining <= 0.0 or not evidence_receiving.poll(remaining):
                raise TimeoutError("Packet2B RSS bounded receive timed out")

        try:
            controller.run("response_poll", poll_for_response)
        except TimeoutError as error:
            raise _rss_launcher_failure(
                "worker_receive",
                "timeout",
                launcher_rss,
                worker_pid,
            ) from error
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "response_poll",
                launcher_rss,
                process,
                started,
            ) from error
        try:
            raw_response = controller.run(
                "response_receive",
                lambda: evidence_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES),
            )
        except EOFError as error:
            if not process.is_alive():
                if process.exitcode not in (None, 0):
                    raise _rss_launcher_failure(
                        "worker_exit",
                        "nonzero_exit",
                        launcher_rss,
                        worker_pid,
                    ) from error
            raise _rss_launcher_failure(
                "worker_receive",
                "missing_evidence",
                launcher_rss,
                worker_pid,
            ) from error
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "response_receive",
                launcher_rss,
                process,
                started,
            ) from error
        try:
            response = controller.run(
                "response_decode",
                lambda: _decode_rss_worker_response(raw_response),
            )
        except (ValueError, ValidationError) as error:
            raise _rss_launcher_failure(
                "worker_receive",
                "invalid_evidence",
                launcher_rss,
                worker_pid,
            ) from error
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "response_decode",
                launcher_rss,
                process,
                started,
            ) from error
        if expected_command is None:
            if not isinstance(response, _RssProtocolFailure) or response.receiving_role != "worker":
                raise _rss_launcher_failure(
                    "worker_receive",
                    "invalid_evidence",
                    launcher_rss,
                    worker_pid,
                )
            bound_response: _RssWorkerResponse = response
        else:
            bound_response = _bind_rss_worker_response(
                expected_command,
                response,
                worker_pid,
                os.getpid(),
                launcher_rss,
            )
        remaining = deadline - time.monotonic()
        if remaining <= 0.0:
            raise _rss_launcher_failure(
                "worker_exit",
                "timeout",
                launcher_rss,
                worker_pid,
            )
        try:
            controller.run("process_join", lambda: process.join(remaining))
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "process_join",
                launcher_rss,
                process,
                started,
            ) from error
        if process.is_alive():
            raise _rss_launcher_failure(
                "worker_exit",
                "timeout",
                launcher_rss,
                worker_pid,
            )

        def require_successful_exit() -> None:
            if process.exitcode != 0:
                raise _rss_launcher_failure(
                    "worker_exit",
                    "nonzero_exit",
                    launcher_rss,
                    worker_pid,
                )

        try:
            controller.run("exit_status", require_successful_exit)
        except _RssLaunchFailure:
            raise
        except (OSError, KeyboardInterrupt) as error:
            raise _rss_launcher_injected_failure(
                "exit_status",
                launcher_rss,
                process,
                started,
            ) from error

        try:
            controller.run(
                "trailing_eof_receive",
                lambda: _rss_require_expected_eof(evidence_receiving),
            )
        except (OSError, KeyboardInterrupt, AssertionError) as error:
            raise _rss_launcher_injected_failure(
                "trailing_eof_receive",
                launcher_rss,
                process,
                started,
            ) from error
        completed = (launcher_rss, bound_response)
    except _RssLaunchFailure as error:
        primary = error

    if started and process.is_alive():
        terminate_completed = cleanup.attempt("child_terminate", process.terminate)
        if terminate_completed:
            cleanup.attempt(
                "child_reap_join",
                lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
            )
    if started and process.is_alive():
        kill_completed = cleanup.attempt("child_kill", process.kill)
        if kill_completed:
            cleanup.attempt(
                "child_kill_join",
                lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
            )
    if started and process.is_alive():
        process.kill()
        process.join(_RSS_REAP_TIMEOUT_SECONDS)
    if not started or not process.is_alive():
        _close_rss_process_with_cleanup(cleanup, "child_process_close", process)
    _close_rss_connection_with_cleanup(
        cleanup,
        "child_evidence_send_close",
        evidence_sending,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "child_evidence_receive_close",
        evidence_receiving,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "child_command_send_close",
        command_sending,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "child_command_receive_close",
        command_receiving,
    )
    if primary is not None:
        primary.attach_secondary_failures(cleanup.secondary_failures)
        raise primary
    if cleanup.secondary_failures:
        if started and worker_pid is not None:
            reason: _RssLaunchFailureReason = _RssLauncherFailureObservation(
                worker_pid=worker_pid,
                failure_phase="cleanup",
                failure_code="cleanup_failure",
            )
        else:
            reason = _RssCleanupReason()
        raise _RssLaunchFailure(
            reason,
            launcher_rss,
            cleanup.secondary_failures,
        )
    if completed is None:
        raise AssertionError("Packet2B RSS worker launch completed without a result")
    return completed


def _rss_coordinator_failure_response(
    command: _RssProbeCommand | _RssMeasurementCommand,
    error: _RssLaunchFailure,
    coordinator_pid: _RssProcessId,
) -> (
    _RssProbeStartFailure
    | _RssMeasurementStartFailure
    | _RssProbeWorkerFailure
    | _RssMeasurementWorkerFailure
):
    if error.worker_pid is None:
        if not isinstance(error.reason, (_RssProcessStartReason, _RssCleanupReason)):
            raise AssertionError("Packet2B RSS pre-start failure has child provenance") from error
        if isinstance(command, _RssProbeCommand):
            return _RssProbeStartFailure(
                job_identity=command.job_identity,
                coordinator_pid=coordinator_pid,
                launcher_rss_kib=error.launcher_rss_kib,
                reason=error.reason,
                secondary_failures=error.secondary_failures,
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            )
        return _RssMeasurementStartFailure(
            job_identity=command.job_identity,
            variant=command.variant,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=error.launcher_rss_kib,
            reason=error.reason,
            secondary_failures=error.secondary_failures,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
    if isinstance(command, _RssProbeCommand):
        if not isinstance(
            error.reason,
            (_RssLauncherFailureObservation, _RssWorkerProbeFailure),
        ):
            raise AssertionError("Packet2B RSS probe failure role was misclassified") from error
        return _RssProbeWorkerFailure(
            job_identity=command.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=error.launcher_rss_kib,
            detail=error.reason,
            secondary_failures=error.secondary_failures,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
    if not isinstance(
        error.reason,
        (_RssLauncherFailureObservation, _RssWorkerMeasurementFailure),
    ):
        raise AssertionError("Packet2B RSS measurement failure role was misclassified") from error
    return _RssMeasurementWorkerFailure(
        job_identity=command.job_identity,
        variant=command.variant,
        coordinator_pid=coordinator_pid,
        launcher_rss_kib=error.launcher_rss_kib,
        detail=error.reason,
        secondary_failures=error.secondary_failures,
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )


def _rss_coordinator_entrypoint(
    command_receiving: Connection,
    response_sending: Connection,
    options: _RssCoordinatorEntrypointOptions | None = None,
) -> None:
    entrypoint_options = _RssCoordinatorEntrypointOptions() if options is None else options
    process_context = multiprocessing.get_context("spawn")
    coordinator_pid = os.getpid()
    coordinator_ppid = os.getppid()
    start_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    try:
        while True:
            try:
                raw_command = command_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
            except EOFError:
                return
            except OSError:
                _send_rss_wire(
                    response_sending,
                    _RssProtocolFailure(
                        receiving_role="coordinator",
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    ),
                )
                return
            try:
                command = _decode_rss_coordinator_command(raw_command)
            except (ValueError, ValidationError):
                _send_rss_wire(
                    response_sending,
                    _RssProtocolFailure(
                        receiving_role="coordinator",
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    ),
                )
                continue

            if isinstance(command, _RssReadinessCommand):
                try:
                    _require_rss_thread_environment()
                    if multiprocessing.get_start_method() != "spawn":
                        raise RuntimeError("Packet2B RSS coordinator did not use spawn")
                    response: _RssCoordinatorResponse = _RssReadinessSuccess(
                        coordinator_pid=coordinator_pid,
                        coordinator_ppid=coordinator_ppid,
                        coordinator_start_method="spawn",
                        start_rss_kib=start_rss,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                except RuntimeError:
                    response = _RssReadinessFailure(
                        coordinator_pid=coordinator_pid,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                _send_rss_wire(response_sending, response)
                continue

            if isinstance(command, _RssShutdownCommand):
                shutdown_cleanup = _RssCleanupCollector(
                    _RssLifecycleController(entrypoint_options.shutdown_fault_plan)
                )
                shutdown_cleanup.attempt(
                    "coordinator_command_receive_close",
                    lambda: _close_rss_connection(command_receiving),
                )
                if shutdown_cleanup.secondary_failures:
                    shutdown_response: _RssCoordinatorResponse = _RssShutdownFailure(
                        coordinator_pid=coordinator_pid,
                        secondary_failures=shutdown_cleanup.secondary_failures,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                else:
                    shutdown_response = _RssShutdownSuccess(
                        coordinator_pid=coordinator_pid,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                _send_rss_wire(
                    response_sending,
                    shutdown_response,
                )
                return

            try:
                launcher_rss, worker_response = _launch_rss_worker(
                    process_context,
                    raw_command,
                    entrypoint_options.worker_launch_options,
                )
                if isinstance(command, _RssProbeCommand) and isinstance(
                    worker_response, _RssWorkerProbeSuccess
                ):
                    response = _RssBrokerProbeSuccess(
                        job_identity=command.job_identity,
                        coordinator_pid=coordinator_pid,
                        launcher_rss_kib=launcher_rss,
                        worker=worker_response,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                elif isinstance(command, _RssMeasurementCommand) and isinstance(
                    worker_response, _RssWorkerMeasurementSuccess
                ):
                    response = _RssMeasurementSuccess(
                        job_identity=command.job_identity,
                        coordinator_pid=coordinator_pid,
                        launcher_rss_kib=launcher_rss,
                        worker=worker_response,
                        protocol_digest=_RSS_PROTOCOL_DIGEST,
                    )
                else:
                    raise RuntimeError("Packet2B RSS worker returned the wrong response role")
            except _RssLaunchFailure as error:
                response = _rss_coordinator_failure_response(
                    command,
                    error,
                    coordinator_pid,
                )
            _send_rss_wire(response_sending, response)
    finally:
        _close_rss_connection(command_receiving)
        _close_rss_connection(response_sending)


def _rss_mutant_coordinator_entrypoint(
    command_receiving: Connection,
    response_sending: Connection,
    behavior: _RssCoordinatorResponseBehavior,
) -> None:
    try:
        raw_command = command_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
        command = _decode_rss_coordinator_command(raw_command)
        if behavior == "missing_record":
            return
        if behavior == "oversized_response":
            response_sending.send_bytes(b"x" * (_RSS_MAX_WIRE_BYTES + 1))
            return
        coordinator_pid = os.getpid()
        if behavior == "shutdown_trailing_record":
            if not isinstance(command, _RssShutdownCommand):
                raise RuntimeError("Packet2B RSS shutdown mutant received the wrong command")
            shutdown = _RssShutdownSuccess(
                coordinator_pid=coordinator_pid,
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            )
            _send_rss_wire(response_sending, shutdown)
            _send_rss_wire(response_sending, shutdown)
            return
        if not isinstance(command, _RssProbeCommand):
            raise RuntimeError("Packet2B RSS ordinary mutant received the wrong command")
        worker = _RssWorkerProbeSuccess(
            job_identity=command.job_identity,
            worker_pid=coordinator_pid + 1,
            worker_ppid=coordinator_pid,
            worker_start_method="spawn",
            entry_rss_kib=1,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
        response = _RssBrokerProbeSuccess(
            job_identity=command.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            worker=worker,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
        _send_rss_wire(response_sending, response)
        if behavior == "ordinary_two_records":
            _send_rss_wire(response_sending, response)
    finally:
        _close_rss_connection(command_receiving)
        _close_rss_connection(response_sending)


def _exercise_rss_coordinator_response_mutant(
    behavior: _RssCoordinatorResponseBehavior,
) -> _RssParentLifecycleFailure:
    process_context = multiprocessing.get_context("spawn")
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    response_receiving, response_sending = process_context.Pipe(duplex=False)
    process = process_context.Process(
        target=_rss_mutant_coordinator_entrypoint,
        args=(command_receiving, response_sending, behavior),
    )
    existing_children = {child.pid for child in multiprocessing.active_children()}
    process.start()
    _close_rss_connection(command_receiving)
    _close_rss_connection(response_sending)
    deadline = time.monotonic() + _RSS_REAP_TIMEOUT_SECONDS
    primary: _RssParentLifecycleFailure | None = None
    try:
        command: _RssCoordinatorCommand
        if behavior == "shutdown_trailing_record":
            command = _RssShutdownCommand()
        else:
            command = _RssProbeCommand(job_identity="parent_completion_probe")
        _send_rss_wire(command_sending, command)
        _close_rss_connection(command_sending)
        try:
            raw_response = _receive_rss_wire(response_receiving, deadline)
        except EOFError as error:
            raise _RssParentLifecycleFailure(
                "worker_receive",
                "missing_evidence",
            ) from error
        except OSError as error:
            raise _RssParentLifecycleFailure(
                "worker_receive",
                "invalid_evidence",
            ) from error
        try:
            response = _decode_rss_coordinator_response(raw_response)
        except (ValueError, ValidationError) as error:
            raise _RssParentLifecycleFailure(
                "worker_receive",
                "invalid_evidence",
            ) from error
        process.join(max(0.0, deadline - time.monotonic()))
        if process.is_alive():
            raise _RssParentLifecycleFailure("worker_exit", "timeout")
        if process.exitcode != 0:
            raise _RssParentLifecycleFailure("worker_exit", "nonzero_exit")
        if behavior == "ordinary_eof_after_record":
            assert isinstance(response, _RssBrokerProbeSuccess)
            try:
                response_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
            except EOFError as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "missing_evidence",
                ) from error
        try:
            response_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
        except EOFError as error:
            raise _RssParentLifecycleFailure(
                "trailing_ipc",
                "trailing_evidence",
            ) from error
        except OSError as error:
            raise _RssParentLifecycleFailure(
                "trailing_ipc",
                "trailing_evidence",
            ) from error
        raise _RssParentLifecycleFailure("trailing_ipc", "trailing_evidence")
    except _RssParentLifecycleFailure as error:
        primary = error

    cleanup = _RssCleanupCollector(_RssLifecycleController())
    if process.is_alive():
        cleanup.attempt("coordinator_terminate", process.terminate)
        cleanup.attempt(
            "coordinator_reap_join",
            lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
        )
    if process.is_alive():
        cleanup.attempt("coordinator_kill", process.kill)
        cleanup.attempt(
            "coordinator_kill_join",
            lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
        )
    if not process.is_alive():
        cleanup.attempt("coordinator_process_close", process.close)
    cleanup.attempt(
        "coordinator_response_receive_close",
        lambda: _close_rss_connection(response_receiving),
    )
    cleanup.attempt(
        "coordinator_command_send_close",
        lambda: _close_rss_connection(command_sending),
    )
    if primary is None:
        primary = _RssParentLifecycleFailure("cleanup", "cleanup_failure")
    primary.attach_secondary_failures(cleanup.secondary_failures)
    assert {child.pid for child in multiprocessing.active_children()} == existing_children
    return primary


type _RssSupervisionFailure = _RssLaunchFailure | _RssParentLifecycleFailure


def _rss_require_expected_eof(connection: Connection) -> None:
    try:
        connection.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
    except EOFError:
        return
    raise AssertionError("Packet2B RSS lifecycle fixture expected EOF")


def _exercise_rss_lifecycle_fault(
    action: _RssLifecycleAction,
    timing: _RssFaultTiming,
    exception_kind: _RssInjectedExceptionKind,
) -> _RssSupervisionFailure:
    fault_plan = _RssFaultPlan(
        faults=(
            _RssInjectedFault(
                action=action,
                timing=timing,
                exception_kind=exception_kind,
            ),
        )
    )
    existing_children = {process.pid for process in multiprocessing.active_children()}
    observer = _RssResourceObserver()
    if action.startswith("shutdown_"):
        harness = _start_rss_test_coordinator(
            harness_options=_RssCoordinatorHarnessOptions(fault_plan=fault_plan),
            observer=observer,
        )
        with pytest.raises(_RssParentLifecycleFailure) as shutdown_captured:
            harness.close()
        primary: _RssSupervisionFailure = shutdown_captured.value
    else:
        process_context = multiprocessing.get_context("spawn")
        with pytest.raises(_RssLaunchFailure) as launcher_captured:
            _launch_rss_worker(
                process_context,
                _rss_wire_bytes(_RssProbeCommand(job_identity=f"live_{action}")),
                _RssWorkerLaunchOptions(fault_plan=fault_plan),
                observer,
            )
        primary = launcher_captured.value
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children
    return primary


def _exercise_oversized_rss_receive(receiver_role: _RssReceiverRole) -> _RssProtocolFailure:
    process_context = multiprocessing.get_context("spawn")
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    response_receiving, response_sending = process_context.Pipe(duplex=False)
    target = (
        _rss_coordinator_entrypoint if receiver_role == "coordinator" else _rss_worker_entrypoint
    )
    process = process_context.Process(
        target=target,
        args=(command_receiving, response_sending),
    )
    process.start()
    _close_rss_connection(command_receiving)
    _close_rss_connection(response_sending)
    deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
    try:
        try:
            command_sending.send_bytes(b"x" * (_RSS_MAX_WIRE_BYTES + 1))
        except BrokenPipeError:
            pass
        _close_rss_connection(command_sending)
        raw_response = _receive_rss_wire(response_receiving, deadline)
        if receiver_role == "coordinator":
            decoded_response: _RssCoordinatorResponse | _RssWorkerResponse = (
                _decode_rss_coordinator_response(raw_response)
            )
        else:
            decoded_response = _decode_rss_worker_response(raw_response)
        assert isinstance(decoded_response, _RssProtocolFailure)
        remaining = deadline - time.monotonic()
        assert remaining > 0.0
        process.join(remaining)
        assert not process.is_alive()
        assert process.exitcode == 0
        with pytest.raises(EOFError):
            response_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
        return decoded_response
    finally:
        _reap_rss_process(process)
        for connection in (
            command_receiving,
            command_sending,
            response_receiving,
            response_sending,
        ):
            _close_rss_connection(connection)
        if not process.is_alive() and process.exitcode is not None:
            process.close()


def _cleanup_rss_coordinator_resources(
    resources: _RssCoordinatorOwnedResources,
    controller: _RssLifecycleController,
    primary: _RssParentLifecycleFailure | None = None,
) -> _RssParentLifecycleFailure | None:
    cleanup = _RssCleanupCollector(controller)
    process = resources.process
    if process.is_alive():
        terminate_completed = cleanup.attempt("coordinator_terminate", process.terminate)
        if terminate_completed:
            cleanup.attempt(
                "coordinator_reap_join",
                lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
            )
    if process.is_alive():
        kill_completed = cleanup.attempt("coordinator_kill", process.kill)
        if kill_completed:
            cleanup.attempt(
                "coordinator_kill_join",
                lambda: process.join(_RSS_REAP_TIMEOUT_SECONDS),
            )
    if process.is_alive():
        process.kill()
        process.join(_RSS_REAP_TIMEOUT_SECONDS)
    if not process.is_alive():
        _close_rss_process_with_cleanup(cleanup, "coordinator_process_close", process)
    _close_rss_connection_with_cleanup(
        cleanup,
        "coordinator_response_send_close",
        resources.response_sending,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "coordinator_response_receive_close",
        resources.response_receiving,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "coordinator_command_send_close",
        resources.command_sending,
    )
    _close_rss_connection_with_cleanup(
        cleanup,
        "coordinator_command_receive_close",
        resources.command_receiving,
    )
    if primary is not None:
        primary.attach_secondary_failures(cleanup.secondary_failures)
        return primary
    if cleanup.secondary_failures:
        return _RssParentLifecycleFailure(
            "cleanup",
            "cleanup_failure",
            cleanup.secondary_failures,
        )
    return None


def _rss_parent_injected_failure(
    action: _RssLifecycleAction,
) -> _RssParentLifecycleFailure:
    if action in ("command_send", "shutdown_send"):
        return _RssParentLifecycleFailure("worker_receive", "missing_evidence")
    if action in (
        "response_poll",
        "response_receive",
        "response_decode",
        "shutdown_receive",
        "shutdown_decode",
    ):
        return _RssParentLifecycleFailure("worker_receive", "invalid_evidence")
    if action in ("process_join", "shutdown_join"):
        return _RssParentLifecycleFailure("worker_exit", "timeout")
    if action in ("exit_status", "shutdown_exit_status"):
        return _RssParentLifecycleFailure("worker_exit", "nonzero_exit")
    return _RssParentLifecycleFailure("trailing_ipc", "trailing_evidence")


class _RssCoordinatorHarness:
    __slots__ = (
        "_closed",
        "_controller",
        "_resources",
        "broker_probe",
        "direct_probe",
        "direct_probe_launcher_rss_kib",
        "measurement_responses",
        "parent_hwm_after_contamination_kib",
        "parent_hwm_before_contamination_kib",
        "readiness",
        "worker_pids",
    )

    def __init__(
        self,
        resources: _RssCoordinatorOwnedResources,
        readiness: _RssReadinessSuccess,
        options: _RssCoordinatorHarnessOptions | None = None,
    ) -> None:
        harness_options = _RssCoordinatorHarnessOptions() if options is None else options
        self._resources = resources
        self._controller = _RssLifecycleController(harness_options.fault_plan)
        self._closed = False
        self.readiness = readiness
        self.parent_hwm_before_contamination_kib = 0
        self.parent_hwm_after_contamination_kib = 0
        self.direct_probe_launcher_rss_kib = 0
        self.direct_probe: _RssWorkerProbeSuccess | None = None
        self.broker_probe: _RssBrokerProbeSuccess | None = None
        self.measurement_responses: list[_RssMeasurementSuccess] = []
        self.worker_pids: set[_RssProcessId] = set()

    def request(self, command: _RssCoordinatorCommand) -> _RssCoordinatorResponse:
        response_receiving = self._resources.response_receiving
        command_sending = self._resources.command_sending
        if response_receiving.poll(0.0):
            raise AssertionError("Packet2B RSS coordinator queued evidence before a command")
        raw_command = _rss_wire_bytes(command)
        deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
        primary: _RssParentLifecycleFailure | None = None
        bound: _RssCoordinatorResponse | None = None
        try:
            try:
                self._controller.run(
                    "command_send",
                    lambda: command_sending.send_bytes(raw_command),
                )
            except (OSError, KeyboardInterrupt) as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "missing_evidence",
                ) from error
            try:
                self._controller.run(
                    "response_poll",
                    lambda: _require_rss_response_poll(response_receiving, deadline),
                )
            except TimeoutError as error:
                raise _RssParentLifecycleFailure("worker_receive", "timeout") from error
            except (OSError, KeyboardInterrupt) as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "invalid_evidence",
                ) from error
            try:
                raw_response = self._controller.run(
                    "response_receive",
                    lambda: response_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES),
                )
            except EOFError as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "missing_evidence",
                ) from error
            except (OSError, KeyboardInterrupt) as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "invalid_evidence",
                ) from error
            try:
                response = self._controller.run(
                    "response_decode",
                    lambda: _decode_rss_coordinator_response(raw_response),
                )
                bound = _bind_rss_coordinator_response(
                    command,
                    response,
                    self.readiness.coordinator_pid,
                    self.readiness.coordinator_ppid,
                )
            except (ValueError, ValidationError, OSError, KeyboardInterrupt) as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "invalid_evidence",
                ) from error
            if response_receiving.poll(0.0):
                try:
                    response_receiving.recv_bytes(maxlength=_RSS_MAX_WIRE_BYTES)
                except EOFError as error:
                    raise _RssParentLifecycleFailure(
                        "worker_receive",
                        "missing_evidence",
                    ) from error
                raise _RssParentLifecycleFailure("trailing_ipc", "trailing_evidence")
            if not self._resources.process.is_alive():
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "missing_evidence",
                )
        except _RssParentLifecycleFailure as error:
            primary = error
        if primary is not None:
            cleaned = _cleanup_rss_coordinator_resources(
                self._resources,
                self._controller,
                primary,
            )
            self._closed = True
            assert cleaned is primary
            raise primary
        if bound is None:
            raise AssertionError("Packet2B RSS coordinator request completed without a response")
        return bound

    def raw_request(self, raw_command: bytes) -> _RssCoordinatorResponse:
        if len(raw_command) > _RSS_MAX_WIRE_BYTES:
            raise ValueError("Packet2B RSS parent refused an oversized command")
        if self._resources.response_receiving.poll(0.0):
            raise AssertionError("Packet2B RSS coordinator queued evidence before a command")
        self._resources.command_sending.send_bytes(raw_command)
        deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
        response = _decode_rss_coordinator_response(
            _receive_rss_wire(self._resources.response_receiving, deadline)
        )
        if self._resources.response_receiving.poll(0.0):
            raise AssertionError("Packet2B RSS coordinator sent unsolicited trailing evidence")
        if (
            not isinstance(response, _RssProtocolFailure)
            or response.receiving_role != "coordinator"
        ):
            raise AssertionError("Packet2B RSS invalid command received non-protocol evidence")
        if not self._resources.process.is_alive():
            raise AssertionError("Packet2B RSS coordinator died after a protocol response")
        return response

    def close(self) -> None:
        if self._closed:
            connections = (
                self._resources.command_receiving,
                self._resources.command_sending,
                self._resources.response_receiving,
                self._resources.response_sending,
            )
            if not all(connection.closed for connection in connections):
                raise AssertionError("Packet2B RSS cleaned harness retained an open connection")
            return
        deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
        primary: _RssParentLifecycleFailure | None = None
        response_receiving = self._resources.response_receiving
        command_sending = self._resources.command_sending
        process = self._resources.process
        try:
            if response_receiving.poll(0.0):
                raise _RssParentLifecycleFailure("trailing_ipc", "trailing_evidence")
            try:
                self._controller.run(
                    "shutdown_send",
                    lambda: _send_rss_wire(command_sending, _RssShutdownCommand()),
                )
            except (OSError, KeyboardInterrupt) as error:
                raise _rss_parent_injected_failure("shutdown_send") from error
            try:
                raw_response = self._controller.run(
                    "shutdown_receive",
                    lambda: _receive_rss_wire(response_receiving, deadline),
                )
            except TimeoutError as error:
                raise _RssParentLifecycleFailure("worker_receive", "timeout") from error
            except EOFError as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "missing_evidence",
                ) from error
            except (OSError, KeyboardInterrupt) as error:
                raise _rss_parent_injected_failure("shutdown_receive") from error
            try:
                response = self._controller.run(
                    "shutdown_decode",
                    lambda: _decode_rss_coordinator_response(raw_response),
                )
                bound = _bind_rss_coordinator_response(
                    _RssShutdownCommand(),
                    response,
                    self.readiness.coordinator_pid,
                    self.readiness.coordinator_ppid,
                )
            except (OSError, KeyboardInterrupt) as error:
                raise _rss_parent_injected_failure("shutdown_decode") from error
            except (ValueError, ValidationError) as error:
                raise _RssParentLifecycleFailure(
                    "worker_receive",
                    "invalid_evidence",
                ) from error
            if isinstance(bound, _RssShutdownFailure):
                primary = _RssParentLifecycleFailure(
                    "cleanup",
                    "cleanup_failure",
                    bound.secondary_failures,
                    bound,
                )
            elif not isinstance(bound, _RssShutdownSuccess):
                raise _RssParentLifecycleFailure("worker_receive", "invalid_evidence")
            remaining = deadline - time.monotonic()
            if remaining <= 0.0:
                raise _RssParentLifecycleFailure("worker_exit", "timeout")
            try:
                self._controller.run(
                    "shutdown_join",
                    lambda: process.join(remaining),
                )
            except (OSError, KeyboardInterrupt) as error:
                raise _rss_parent_injected_failure("shutdown_join") from error
            if process.is_alive():
                raise _RssParentLifecycleFailure("worker_exit", "timeout")

            def require_successful_exit() -> None:
                if process.exitcode != 0:
                    raise _RssParentLifecycleFailure("worker_exit", "nonzero_exit")

            try:
                self._controller.run("shutdown_exit_status", require_successful_exit)
            except _RssParentLifecycleFailure:
                raise
            except (OSError, KeyboardInterrupt) as error:
                raise _rss_parent_injected_failure("shutdown_exit_status") from error
            try:
                self._controller.run(
                    "shutdown_trailing_eof_receive",
                    lambda: _rss_require_expected_eof(response_receiving),
                )
            except (OSError, KeyboardInterrupt, AssertionError) as error:
                raise _rss_parent_injected_failure("shutdown_trailing_eof_receive") from error
        except _RssParentLifecycleFailure as error:
            if primary is None:
                primary = error

        cleaned = _cleanup_rss_coordinator_resources(
            self._resources,
            self._controller,
            primary,
        )
        self._closed = True
        if cleaned is not None:
            raise cleaned


@pytest.fixture(scope="module", autouse=True)
def rss_coordinator() -> Iterator[_RssCoordinatorHarness]:
    assert sys.platform == "linux"
    assert Path("/proc/self/status").is_file()
    _require_rss_thread_environment()
    process_context = multiprocessing.get_context("spawn")
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    response_receiving, response_sending = process_context.Pipe(duplex=False)
    process = process_context.Process(
        target=_rss_coordinator_entrypoint,
        args=(command_receiving, response_sending),
    )
    resources = _RssCoordinatorOwnedResources(
        process=process,
        command_receiving=command_receiving,
        command_sending=command_sending,
        response_receiving=response_receiving,
        response_sending=response_sending,
    )
    process.daemon = False
    harness: _RssCoordinatorHarness | None = None
    try:
        process.start()
        _close_rss_connection(command_receiving)
        _close_rss_connection(response_sending)
        _send_rss_wire(command_sending, _RssReadinessCommand())
        deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
        readiness_response = _decode_rss_coordinator_response(
            _receive_rss_wire(response_receiving, deadline)
        )
        assert isinstance(readiness_response, _RssReadinessSuccess)
        assert readiness_response.coordinator_pid == process.pid
        assert readiness_response.coordinator_ppid == os.getpid()
        assert readiness_response.coordinator_start_method == "spawn"
        assert readiness_response.start_rss_kib > 0
        assert not response_receiving.poll(0.0)
        harness = _RssCoordinatorHarness(
            resources,
            readiness_response,
        )

        parent_before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        page_size = os.sysconf("SC_PAGE_SIZE")
        assert isinstance(page_size, int) and page_size > 0
        parent_hwm_contaminant = bytearray(268_435_456)
        for offset in range(0, len(parent_hwm_contaminant), page_size):
            parent_hwm_contaminant[offset] = 1
        parent_hwm_contaminant[-1] = 1
        parent_after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        del parent_hwm_contaminant
        gc.collect()
        assert parent_after - parent_before >= 131_072
        harness.parent_hwm_before_contamination_kib = parent_before
        harness.parent_hwm_after_contamination_kib = parent_after

        direct_command = _RssProbeCommand(job_identity="direct_parent_probe")
        direct_launcher_rss, direct_response = _launch_rss_worker(
            process_context,
            _rss_wire_bytes(direct_command),
        )
        assert isinstance(direct_response, _RssWorkerProbeSuccess)
        assert direct_response.worker_ppid == os.getpid()
        assert direct_response.worker_start_method == "spawn"
        assert direct_response.entry_rss_kib >= parent_after
        harness.direct_probe_launcher_rss_kib = direct_launcher_rss
        harness.direct_probe = direct_response
        harness.worker_pids.add(direct_response.worker_pid)

        broker_response = harness.request(_RssProbeCommand(job_identity="broker_probe"))
        assert isinstance(broker_response, _RssBrokerProbeSuccess)
        assert broker_response.coordinator_pid == readiness_response.coordinator_pid
        assert broker_response.worker.worker_ppid == readiness_response.coordinator_pid
        assert broker_response.worker.worker_start_method == "spawn"
        assert parent_after - broker_response.launcher_rss_kib >= 131_072
        assert parent_after - broker_response.worker.entry_rss_kib >= 131_072
        assert broker_response.worker.worker_pid not in harness.worker_pids
        harness.worker_pids.add(broker_response.worker.worker_pid)
        harness.broker_probe = broker_response
        yield harness
    finally:
        if harness is not None:
            harness.close()
        else:
            cleaned = _cleanup_rss_coordinator_resources(
                resources,
                _RssLifecycleController(),
            )
            if cleaned is not None:
                raise cleaned


def _start_rss_test_coordinator(
    entrypoint_options: _RssCoordinatorEntrypointOptions | None = None,
    harness_options: _RssCoordinatorHarnessOptions | None = None,
    observer: _RssResourceObserver | None = None,
) -> _RssCoordinatorHarness:
    process_context = multiprocessing.get_context("spawn")
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    response_receiving, response_sending = process_context.Pipe(duplex=False)
    process = process_context.Process(
        target=_rss_coordinator_entrypoint,
        args=(command_receiving, response_sending, entrypoint_options),
    )
    resources = _RssCoordinatorOwnedResources(
        process=process,
        command_receiving=command_receiving,
        command_sending=command_sending,
        response_receiving=response_receiving,
        response_sending=response_sending,
    )
    if observer is not None:
        observer.observe(
            process,
            (
                command_receiving,
                command_sending,
                response_receiving,
                response_sending,
            ),
        )
    try:
        process.start()
        _close_rss_connection(command_receiving)
        _close_rss_connection(response_sending)
        _send_rss_wire(command_sending, _RssReadinessCommand())
        deadline = time.monotonic() + _RSS_JOB_TIMEOUT_SECONDS
        readiness = _decode_rss_coordinator_response(
            _receive_rss_wire(response_receiving, deadline)
        )
        if not isinstance(readiness, _RssReadinessSuccess):
            raise AssertionError("Packet2B RSS test coordinator did not become ready")
        _bind_rss_coordinator_response(
            _RssReadinessCommand(),
            readiness,
            process.pid or 1,
            os.getpid(),
        )
        return _RssCoordinatorHarness(resources, readiness, harness_options)
    except BaseException as error:
        cleaned = _cleanup_rss_coordinator_resources(
            resources,
            _RssLifecycleController(),
        )
        if cleaned is not None:
            raise cleaned from error
        raise


def _assert_rss_observer_closed(observer: _RssResourceObserver) -> None:
    if observer.process is None:
        raise AssertionError("Packet2B RSS resource observer did not receive a process")
    assert all(connection.closed for connection in observer.connections)
    with pytest.raises(ValueError, match="process object is closed"):
        observer.process.is_alive()


type _RssWireInstances = tuple[
    tuple[_RssCoordinatorCommand, ...],
    tuple[_RssWorkerCommand, ...],
    tuple[_RssCoordinatorResponse, ...],
    tuple[_RssWorkerResponse, ...],
]


def _rss_test_scientific_evidence() -> _RssScientificEvidence:
    zero_digest: Sha256Digest = "0" * 64
    field_bytes = 663_552
    comparison_bytes = 331_776
    historical_bytes = 2 * field_bytes + comparison_bytes
    return _RssScientificEvidence(
        terminal_state_sha256=zero_digest,
        terminal_covector_sha256=zero_digest,
        initial_covector_sha256=zero_digest,
        objective_sha256=zero_digest,
        objective_binary64_sha256=zero_digest,
        reverse_step_sha256=(),
        checkpoint_sha256=(),
        operation_trace_sha256=zero_digest,
        observed_forward_fft=0,
        observed_inverse_fft=0,
        forward_steps=1,
        regenerated_steps=1,
        reverse_steps=1,
        allocations_sha256=zero_digest,
        storage=G2StorageEvidence(
            field_bytes=field_bytes,
            comparison_chunk_bytes=comparison_bytes,
            checkpoint_file_count=2,
            checkpoint_disk_bytes=2 * field_bytes,
            maximum_live_accepted_states=2,
            maximum_live_comparison_buffers=1,
            maximum_live_comparison_bytes=comparison_bytes,
            maximum_live_historical_bytes=historical_bytes,
            historical_ceiling_bytes=historical_bytes,
        ),
    )


def _rss_canonical_wire_instances(tmp_path: Path) -> _RssWireInstances:
    coordinator_pid = 501
    worker_pid = 601
    probe = _RssProbeCommand(job_identity="wire_probe")
    measurement = _RssMeasurementCommand(
        job_identity="wire_measurement",
        step_count=16,
        checkpoint_stride=4,
        variant="baseline",
        scratch_directory=tmp_path / "wire_measurement",
    )
    worker_probe = _RssWorkerProbeSuccess(
        job_identity=probe.job_identity,
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        entry_rss_kib=1,
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    worker_measurement = _RssWorkerMeasurementSuccess(
        job_identity=measurement.job_identity,
        variant=measurement.variant,
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        peak_rss_kib=1,
        hidden_history_bytes=0,
        hidden_history_sha256=None,
        barrier_count=1,
        scientific=_rss_test_scientific_evidence(),
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    worker_probe_failure = _RssWorkerProbeFailure(
        job_identity=probe.job_identity,
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    worker_measurement_failure = _RssWorkerMeasurementFailure(
        job_identity=measurement.job_identity,
        variant=measurement.variant,
        failure_phase="measurement_execution",
        failure_code="invalid_evidence",
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    coordinator_commands: tuple[_RssCoordinatorCommand, ...] = (
        _RssReadinessCommand(),
        probe,
        measurement,
        _RssShutdownCommand(),
    )
    worker_commands: tuple[_RssWorkerCommand, ...] = (probe, measurement)
    worker_responses: tuple[_RssWorkerResponse, ...] = (
        worker_probe,
        worker_measurement,
        _RssProtocolFailure(
            receiving_role="worker",
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        worker_probe_failure,
        worker_measurement_failure,
    )
    coordinator_responses: tuple[_RssCoordinatorResponse, ...] = (
        _RssReadinessSuccess(
            coordinator_pid=coordinator_pid,
            coordinator_ppid=401,
            coordinator_start_method="spawn",
            start_rss_kib=1,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssBrokerProbeSuccess(
            job_identity=probe.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            worker=worker_probe,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssMeasurementSuccess(
            job_identity=measurement.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            worker=worker_measurement,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssShutdownSuccess(
            coordinator_pid=coordinator_pid,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssProtocolFailure(
            receiving_role="coordinator",
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssReadinessFailure(
            coordinator_pid=coordinator_pid,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssProbeStartFailure(
            job_identity=probe.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            reason=_RssProcessStartReason(),
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssMeasurementStartFailure(
            job_identity=measurement.job_identity,
            variant=measurement.variant,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            reason=_RssProcessStartReason(),
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssProbeWorkerFailure(
            job_identity=probe.job_identity,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            detail=_RssLauncherFailureObservation(
                worker_pid=worker_pid,
                failure_phase="worker_receive",
                failure_code="timeout",
            ),
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssMeasurementWorkerFailure(
            job_identity=measurement.job_identity,
            variant=measurement.variant,
            coordinator_pid=coordinator_pid,
            launcher_rss_kib=1,
            detail=worker_measurement_failure,
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
        _RssShutdownFailure(
            coordinator_pid=coordinator_pid,
            secondary_failures=(
                _RssCleanupSecondaryFailure(
                    action="coordinator_process_close",
                    exception_kind="oserror",
                ),
            ),
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        ),
    )
    return coordinator_commands, worker_commands, coordinator_responses, worker_responses


def _rss_command_lifecycle_state(
    command: _RssCoordinatorCommand,
) -> Literal["initial", "ordinary", "teardown"]:
    if isinstance(command, _RssReadinessCommand):
        return "initial"
    if isinstance(command, _RssShutdownCommand):
        return "teardown"
    return "ordinary"


def _rss_response_command(
    response: _RssCoordinatorResponse,
    commands: tuple[_RssCoordinatorCommand, ...],
) -> _RssCoordinatorCommand:
    readiness, probe, measurement, shutdown = commands
    if isinstance(response, (_RssReadinessSuccess, _RssReadinessFailure)):
        return readiness
    if isinstance(
        response,
        (_RssBrokerProbeSuccess, _RssProbeStartFailure, _RssProbeWorkerFailure),
    ):
        return probe
    if isinstance(
        response,
        (_RssMeasurementSuccess, _RssMeasurementStartFailure, _RssMeasurementWorkerFailure),
    ):
        return measurement
    if isinstance(response, (_RssShutdownSuccess, _RssShutdownFailure)):
        return shutdown
    return probe


def _rss_worker_response_command(
    response: _RssWorkerResponse,
    commands: tuple[_RssWorkerCommand, ...],
) -> _RssWorkerCommand:
    probe, measurement = commands
    if isinstance(response, (_RssWorkerMeasurementSuccess, _RssWorkerMeasurementFailure)):
        return measurement
    return probe


def _assert_rss_failure_pair_matrix(
    model: BaseModel,
    reachable_pairs: frozenset[tuple[_RssFailurePhase, _RssFailureCode]],
) -> None:
    phases: tuple[_RssFailurePhase, ...] = (
        "environment_validation",
        "process_start",
        "worker_receive",
        "worker_exit",
        "trailing_ipc",
        "measurement_execution",
        "cleanup",
    )
    codes: tuple[_RssFailureCode, ...] = (
        "protocol_failure",
        "environment_failure",
        "start_failure",
        "timeout",
        "missing_evidence",
        "invalid_evidence",
        "nonzero_exit",
        "trailing_evidence",
        "cleanup_failure",
    )
    model_type: type[BaseModel] = type(model)
    for phase in phases:
        for code in codes:
            payload = model.model_dump()
            payload["failure_phase"] = phase
            payload["failure_code"] = code
            if (phase, code) in reachable_pairs:
                model_type.model_validate(payload, strict=True)
            else:
                with pytest.raises(ValidationError):
                    model_type.model_validate(payload, strict=True)


def test_rss_failure_models_reject_full_invalid_phase_code_cartesian_complement() -> None:
    coordinator_pid = 501
    worker_pid = 601
    fixed_models: tuple[_RssFailureMatrixEntry, ...] = (
        (
            _RssReadinessFailure(
                coordinator_pid=coordinator_pid,
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            ),
            frozenset({("environment_validation", "environment_failure")}),
        ),
        (
            _RssProcessStartReason(),
            frozenset({("process_start", "start_failure")}),
        ),
        (
            _RssCleanupReason(),
            frozenset({("cleanup", "cleanup_failure")}),
        ),
        (
            _RssLauncherFailureObservation(
                worker_pid=worker_pid,
                failure_phase="worker_receive",
                failure_code="timeout",
            ),
            frozenset(
                {
                    ("worker_receive", "timeout"),
                    ("worker_receive", "missing_evidence"),
                    ("worker_receive", "invalid_evidence"),
                    ("worker_exit", "timeout"),
                    ("worker_exit", "nonzero_exit"),
                    ("trailing_ipc", "trailing_evidence"),
                    ("cleanup", "cleanup_failure"),
                }
            ),
        ),
        (
            _RssWorkerProbeFailure(
                job_identity="phase_probe",
                worker_pid=worker_pid,
                worker_ppid=coordinator_pid,
                worker_start_method="spawn",
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            ),
            frozenset({("environment_validation", "environment_failure")}),
        ),
        (
            _RssWorkerMeasurementFailure(
                job_identity="phase_measurement",
                variant="baseline",
                failure_phase="measurement_execution",
                failure_code="invalid_evidence",
                worker_pid=worker_pid,
                worker_ppid=coordinator_pid,
                worker_start_method="spawn",
                protocol_digest=_RSS_PROTOCOL_DIGEST,
            ),
            frozenset(
                {
                    ("environment_validation", "environment_failure"),
                    ("measurement_execution", "invalid_evidence"),
                }
            ),
        ),
    )
    for model, reachable_pairs in fixed_models:
        _assert_rss_failure_pair_matrix(model, reachable_pairs)

    protocol = _RssProtocolFailure(
        receiving_role="worker",
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    protocol_payload = protocol.model_dump()
    protocol_payload["failure_phase"] = "worker_receive"
    with pytest.raises(ValidationError):
        _RssProtocolFailure.model_validate(protocol_payload, strict=True)


def test_rss_coordinator_precedes_deliberate_parent_hwm_contamination(
    rss_coordinator: _RssCoordinatorHarness,
) -> None:
    direct_probe = rss_coordinator.direct_probe
    broker_probe = rss_coordinator.broker_probe
    assert direct_probe is not None
    assert broker_probe is not None
    assert (
        rss_coordinator.parent_hwm_after_contamination_kib
        - rss_coordinator.parent_hwm_before_contamination_kib
        >= 131_072
    )
    assert (
        rss_coordinator.direct_probe_launcher_rss_kib
        >= rss_coordinator.parent_hwm_after_contamination_kib
    )
    assert direct_probe.entry_rss_kib >= rss_coordinator.parent_hwm_after_contamination_kib
    assert (
        rss_coordinator.parent_hwm_after_contamination_kib - broker_probe.launcher_rss_kib
        >= 131_072
    )
    assert (
        rss_coordinator.parent_hwm_after_contamination_kib - broker_probe.worker.entry_rss_kib
        >= 131_072
    )


def test_rss_launcher_samples_hwm_immediately_before_real_process_start() -> None:
    source = inspect.getsource(_launch_rss_worker)
    source_lines = [line.strip() for line in source.splitlines()]
    deadline = "deadline = time.monotonic() + launch_options.timeout_seconds"
    before_hook = 'controller.before("process_start")'
    hwm_sample = "launcher_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss"
    assert source_lines.count(deadline) == 1
    deadline_index = source_lines.index(deadline)
    before_index = source_lines.index(before_hook)
    assert hwm_sample not in source_lines[:before_index]
    failure_hwm_index = source_lines.index(hwm_sample, before_index)
    hwm_index = source_lines.index(hwm_sample, failure_hwm_index + 1)
    assert deadline_index < before_index < failure_hwm_index < hwm_index
    assert source_lines[hwm_index : hwm_index + 4] == [
        hwm_sample,
        "process.start()",
        "started = True",
        'controller.after("process_start")',
    ]


def test_rss_wire_boundaries_reject_noncanonical_and_role_invalid_commands(
    rss_coordinator: _RssCoordinatorHarness,
) -> None:
    valid_probe = _rss_wire_bytes(_RssProbeCommand(job_identity="protocol_probe"))
    invalid_commands = (
        valid_probe[:-1] + b',"extra":1}',
        b'{"message_kind":"probe_command"}',
        b'{"message_kind":"unknown_command","job_identity":"protocol_probe"}',
        b'{"message_kind":"probe_command","job_identity":7}',
        b'{"job_identity":"protocol_probe","message_kind":"probe_command"}',
        b"",
    )
    process_context = multiprocessing.get_context("spawn")
    for raw_command in invalid_commands:
        coordinator_response = rss_coordinator.raw_request(raw_command)
        assert isinstance(coordinator_response, _RssProtocolFailure)
        assert coordinator_response.receiving_role == "coordinator"
        if not raw_command:
            with pytest.raises(_RssLaunchFailure) as captured:
                _launch_rss_worker(process_context, raw_command)
            assert captured.value.phase == "worker_receive"
            assert captured.value.code == "invalid_evidence"
            continue
        _launcher_rss, worker_response = _launch_rss_worker(process_context, raw_command)
        assert isinstance(worker_response, _RssProtocolFailure)
        assert worker_response.receiving_role == "worker"

    with pytest.raises(ValueError, match="oversized command"):
        rss_coordinator.raw_request(b"x" * (_RSS_MAX_WIRE_BYTES + 1))
    with pytest.raises(_RssLaunchFailure) as captured:
        _launch_rss_worker(process_context, b"x" * (_RSS_MAX_WIRE_BYTES + 1))
    assert captured.value.phase == "worker_receive"
    assert captured.value.code == "invalid_evidence"


def test_every_rss_command_discriminator_is_strict_and_canonical(
    tmp_path: Path,
    rss_coordinator: _RssCoordinatorHarness,
) -> None:
    commands: tuple[_RssCoordinatorCommand, ...] = (
        _RssReadinessCommand(),
        _RssProbeCommand(job_identity="all_discriminator_probe"),
        _RssMeasurementCommand(
            job_identity="all_discriminator_measurement",
            step_count=16,
            checkpoint_stride=4,
            variant="baseline",
            scratch_directory=tmp_path / "not_executed",
        ),
        _RssShutdownCommand(),
    )
    for command in commands:
        raw_command = _rss_wire_bytes(command)
        assert _decode_rss_coordinator_command(raw_command) == command
        wrong_discriminator = raw_command.replace(
            str(command.message_kind).encode("ascii"),
            b"unknown_command",
            1,
        )
        response = rss_coordinator.raw_request(wrong_discriminator)
        assert isinstance(response, _RssProtocolFailure)
        assert response.receiving_role == "coordinator"

    for command in commands[1:3]:
        raw_command = _rss_wire_bytes(command)
        assert _decode_rss_worker_command(raw_command) == command


def test_rss_wire_response_decoders_reject_noncanonical_records(
    rss_coordinator: _RssCoordinatorHarness,
) -> None:
    readiness = _rss_wire_bytes(rss_coordinator.readiness)
    broker_probe = rss_coordinator.broker_probe
    assert broker_probe is not None
    worker_probe = _rss_wire_bytes(broker_probe.worker)
    coordinator_mutants = (
        readiness[:-1] + b',"extra":1}',
        readiness.replace(b'"coordinator_pid":', b'"omitted_pid":'),
        readiness.replace(b"coordinator_readiness_success", b"unknown_response"),
        readiness.replace(
            str(rss_coordinator.readiness.coordinator_pid).encode("ascii"),
            f'"{rss_coordinator.readiness.coordinator_pid}"'.encode("ascii"),
            1,
        ),
        b'{"protocol_digest":"'
        + _RSS_PROTOCOL_DIGEST.encode("ascii")
        + b'","start_rss_kib":1,"coordinator_start_method":"spawn",'
        + b'"coordinator_ppid":1,"coordinator_pid":1,'
        + b'"message_kind":"coordinator_readiness_success"}',
    )
    worker_mutants = (
        worker_probe[:-1] + b',"extra":1}',
        worker_probe.replace(b'"worker_pid":', b'"omitted_pid":'),
        worker_probe.replace(b"worker_probe_success", b"unknown_response"),
        b'{"protocol_digest":"'
        + _RSS_PROTOCOL_DIGEST.encode("ascii")
        + b'","entry_rss_kib":1,"worker_start_method":"spawn",'
        + b'"worker_ppid":1,"worker_pid":1,"job_identity":"probe",'
        + b'"message_kind":"worker_probe_success"}',
    )
    for raw_response in coordinator_mutants:
        with pytest.raises((ValueError, ValidationError)):
            _decode_rss_coordinator_response(raw_response)
    for raw_response in worker_mutants:
        with pytest.raises((ValueError, ValidationError)):
            _decode_rss_worker_response(raw_response)

    wrong_worker_role = _rss_wire_bytes(
        _RssProtocolFailure(
            receiving_role="coordinator",
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
    )
    wrong_coordinator_role = _rss_wire_bytes(
        _RssProtocolFailure(
            receiving_role="worker",
            protocol_digest=_RSS_PROTOCOL_DIGEST,
        )
    )
    with pytest.raises(ValueError, match="worker protocol failure role"):
        _accept_rss_worker_response(
            wrong_worker_role,
            "protocol_failure",
            _RssProbeCommand(job_identity="wrong_worker_role"),
            601,
            501,
        )
    with pytest.raises(ValueError, match="coordinator protocol failure role"):
        _accept_rss_coordinator_response(
            wrong_coordinator_role,
            "protocol_failure",
            _RssProbeCommand(job_identity="wrong_coordinator_role"),
            501,
            401,
        )


@pytest.mark.parametrize("receiver_role", ("coordinator", "worker"))
def test_rss_receivers_reject_oversized_wire_records(
    receiver_role: _RssReceiverRole,
) -> None:
    response = _exercise_oversized_rss_receive(receiver_role)
    assert response.receiving_role == receiver_role


@pytest.mark.parametrize(
    ("behavior", "failure_phase", "failure_code"),
    (
        ("timeout", "worker_receive", "timeout"),
        ("missing_record", "worker_receive", "missing_evidence"),
        ("eof_while_alive", "worker_receive", "missing_evidence"),
        ("two_records", "trailing_ipc", "trailing_evidence"),
        ("bytes_after_record", "trailing_ipc", "trailing_evidence"),
        ("oversized_response", "worker_receive", "invalid_evidence"),
        ("invalid_response", "worker_receive", "invalid_evidence"),
        ("wrong_job_identity", "worker_receive", "invalid_evidence"),
        ("wrong_pid", "worker_receive", "invalid_evidence"),
        ("wrong_ppid", "worker_receive", "invalid_evidence"),
        ("wrong_role", "worker_receive", "invalid_evidence"),
        ("nonzero_after_record", "worker_exit", "nonzero_exit"),
        ("signal_exit", "worker_exit", "nonzero_exit"),
    ),
)
def test_rss_worker_lifecycle_failures_are_bounded_and_reaped(
    behavior: _RssWorkerBehavior,
    failure_phase: _RssFailurePhase,
    failure_code: _RssFailureCode,
) -> None:
    process_context = multiprocessing.get_context("spawn")
    command = _rss_wire_bytes(_RssProbeCommand(job_identity=f"{behavior}_probe"))
    existing_children = {process.pid for process in multiprocessing.active_children()}
    timeout_seconds = 0.25 if behavior == "timeout" else _RSS_JOB_TIMEOUT_SECONDS
    with pytest.raises(_RssLaunchFailure) as captured:
        _launch_rss_worker(
            process_context,
            command,
            _RssWorkerLaunchOptions(
                behavior=behavior,
                timeout_seconds=timeout_seconds,
            ),
        )
    assert captured.value.phase == failure_phase
    assert captured.value.code == failure_code
    assert captured.value.secondary_failures == ()
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_worker_reported_failure_retains_truthful_child_identity() -> None:
    process_context = multiprocessing.get_context("spawn")
    command = _RssProbeCommand(job_identity="reported_worker_failure")
    existing_children = {process.pid for process in multiprocessing.active_children()}
    with pytest.raises(_RssLaunchFailure) as captured:
        _launch_rss_worker(
            process_context,
            _rss_wire_bytes(command),
            _RssWorkerLaunchOptions(behavior="worker_failure"),
        )
    failure = captured.value
    assert isinstance(failure.reason, _RssWorkerProbeFailure)
    assert failure.reason.job_identity == command.job_identity
    assert failure.reason.worker_pid == failure.worker_pid
    assert failure.reason.worker_ppid == os.getpid()
    assert failure.reason.worker_start_method == "spawn"
    assert failure.reason.failure_phase == "environment_validation"
    assert failure.reason.failure_code == "environment_failure"
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_coordinator_maps_launcher_and_worker_failures_without_inventing_provenance(
    tmp_path: Path,
) -> None:
    coordinator_pid = 501
    worker_pid = 601
    probe = _RssProbeCommand(job_identity="mapped_probe")
    measurement = _RssMeasurementCommand(
        job_identity="mapped_measurement",
        step_count=16,
        checkpoint_stride=4,
        variant="baseline",
        scratch_directory=tmp_path / "mapped_measurement",
    )
    probe_report = _RssWorkerProbeFailure(
        job_identity=probe.job_identity,
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    measurement_report = _RssWorkerMeasurementFailure(
        job_identity=measurement.job_identity,
        variant=measurement.variant,
        failure_phase="measurement_execution",
        failure_code="invalid_evidence",
        worker_pid=worker_pid,
        worker_ppid=coordinator_pid,
        worker_start_method="spawn",
        protocol_digest=_RSS_PROTOCOL_DIGEST,
    )
    mapped_probe = _rss_coordinator_failure_response(
        probe,
        _RssLaunchFailure(probe_report, 1),
        coordinator_pid,
    )
    mapped_measurement = _rss_coordinator_failure_response(
        measurement,
        _RssLaunchFailure(measurement_report, 1),
        coordinator_pid,
    )
    assert isinstance(mapped_probe, _RssProbeWorkerFailure)
    assert mapped_probe.detail is probe_report
    assert isinstance(mapped_measurement, _RssMeasurementWorkerFailure)
    assert mapped_measurement.detail is measurement_report
    assert mapped_measurement.variant == measurement.variant

    start = _rss_coordinator_failure_response(
        measurement,
        _RssLaunchFailure(_RssProcessStartReason(), 1),
        coordinator_pid,
    )
    assert isinstance(start, _RssMeasurementStartFailure)
    assert start.variant == measurement.variant
    assert isinstance(start.reason, _RssProcessStartReason)

    launcher = _RssLauncherFailureObservation(
        worker_pid=worker_pid,
        failure_phase="worker_exit",
        failure_code="nonzero_exit",
    )
    mapped_launcher = _rss_coordinator_failure_response(
        probe,
        _RssLaunchFailure(launcher, 1),
        coordinator_pid,
    )
    assert isinstance(mapped_launcher, _RssProbeWorkerFailure)
    assert mapped_launcher.detail is launcher


def test_rss_identity_binders_reject_exact_command_process_and_variant_substitutions(
    tmp_path: Path,
) -> None:
    (
        coordinator_commands,
        _worker_commands,
        coordinator_responses,
        worker_responses,
    ) = _rss_canonical_wire_instances(tmp_path)
    _readiness_command, probe_command, measurement_command, _shutdown_command = coordinator_commands
    assert isinstance(probe_command, _RssProbeCommand)
    assert isinstance(measurement_command, _RssMeasurementCommand)
    worker_probe, worker_measurement, *_worker_failures = worker_responses
    assert isinstance(worker_probe, _RssWorkerProbeSuccess)
    assert isinstance(worker_measurement, _RssWorkerMeasurementSuccess)

    worker_mutants: tuple[tuple[_RssWorkerCommand, _RssWorkerResponse], ...] = (
        (probe_command, worker_probe.model_copy(update={"job_identity": "wrong_probe"})),
        (probe_command, worker_probe.model_copy(update={"worker_pid": 602})),
        (probe_command, worker_probe.model_copy(update={"worker_ppid": 502})),
        (
            measurement_command,
            worker_measurement.model_copy(update={"variant": "stacked"}),
        ),
    )
    for worker_command, worker_response in worker_mutants:
        with pytest.raises(_RssLaunchFailure) as captured:
            _bind_rss_worker_response(worker_command, worker_response, 601, 501, 1)
        assert captured.value.phase == "worker_receive"
        assert captured.value.code == "invalid_evidence"

    for field, original, replacement in (
        ("worker_start_method", b'"spawn"', b'"fork"'),
        (
            "protocol_digest",
            _RSS_PROTOCOL_DIGEST.encode("ascii"),
            b"0" * 64,
        ),
    ):
        raw = _rss_wire_bytes(worker_probe).replace(original, replacement, 1)
        with pytest.raises((ValueError, ValidationError), match=field):
            _decode_rss_worker_response(raw)

    readiness, probe, measurement, *_coordinator_failures = coordinator_responses
    assert isinstance(readiness, _RssReadinessSuccess)
    assert isinstance(probe, _RssBrokerProbeSuccess)
    assert isinstance(measurement, _RssMeasurementSuccess)
    coordinator_mutants: tuple[tuple[_RssCoordinatorCommand, _RssCoordinatorResponse], ...] = (
        (
            coordinator_commands[0],
            readiness.model_copy(update={"coordinator_pid": 502}),
        ),
        (
            coordinator_commands[0],
            readiness.model_copy(update={"coordinator_ppid": 402}),
        ),
        (probe_command, probe.model_copy(update={"job_identity": "wrong_probe"})),
        (probe_command, probe.model_copy(update={"coordinator_pid": 502})),
        (
            probe_command,
            probe.model_copy(
                update={"worker": probe.worker.model_copy(update={"worker_ppid": 502})}
            ),
        ),
        (
            measurement_command,
            measurement.model_copy(
                update={"worker": measurement.worker.model_copy(update={"variant": "stacked"})}
            ),
        ),
    )
    for coordinator_command, coordinator_response in coordinator_mutants:
        with pytest.raises(ValueError):
            _bind_rss_coordinator_response(
                coordinator_command,
                coordinator_response,
                501,
                401,
            )

    readiness_raw = _rss_wire_bytes(readiness).replace(b'"spawn"', b'"fork"', 1)
    with pytest.raises((ValueError, ValidationError), match="coordinator_start_method"):
        _decode_rss_coordinator_response(readiness_raw)


def test_rss_live_parent_ordinary_probe_fault_owns_coordinator_cleanup() -> None:
    existing_children = {process.pid for process in multiprocessing.active_children()}
    observer = _RssResourceObserver()
    harness = _start_rss_test_coordinator(
        harness_options=_RssCoordinatorHarnessOptions(
            fault_plan=_RssFaultPlan(
                faults=(
                    _RssInjectedFault(
                        action="response_decode",
                        timing="after",
                        exception_kind="keyboard_interrupt",
                    ),
                )
            )
        ),
        observer=observer,
    )
    with pytest.raises(_RssParentLifecycleFailure) as captured:
        harness.request(_RssProbeCommand(job_identity="live_parent_probe_fault"))
    primary = captured.value
    assert (primary.phase, primary.code) == ("worker_receive", "invalid_evidence")
    assert primary.secondary_failures == ()
    harness.close()
    harness.close()
    assert captured.value is primary
    assert (primary.phase, primary.code) == ("worker_receive", "invalid_evidence")
    assert primary.secondary_failures == ()
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


@pytest.mark.parametrize("timing", ("before", "after"))
def test_rss_live_measurement_prestart_and_after_start_cleanup_provenance(
    tmp_path: Path,
    timing: _RssFaultTiming,
) -> None:
    existing_children = {process.pid for process in multiprocessing.active_children()}
    observer = _RssResourceObserver()
    harness = _start_rss_test_coordinator(
        entrypoint_options=_RssCoordinatorEntrypointOptions(
            worker_launch_options=_RssWorkerLaunchOptions(
                fault_plan=_RssFaultPlan(
                    faults=(
                        _RssInjectedFault(
                            action="process_start",
                            timing=timing,
                            exception_kind="keyboard_interrupt",
                        ),
                    )
                )
            )
        ),
        observer=observer,
    )
    response = harness.request(
        _RssMeasurementCommand(
            job_identity=f"live_measurement_{timing}",
            step_count=16,
            checkpoint_stride=4,
            variant="baseline",
            scratch_directory=tmp_path / timing,
        )
    )
    if timing == "before":
        assert isinstance(response, _RssMeasurementStartFailure)
        assert isinstance(response.reason, _RssProcessStartReason)
    else:
        assert isinstance(response, _RssMeasurementWorkerFailure)
        assert isinstance(response.detail, _RssLauncherFailureObservation)
        assert (response.detail.failure_phase, response.detail.failure_code) == (
            "cleanup",
            "cleanup_failure",
        )
        assert response.detail.worker_pid > 0
        assert not Path(f"/proc/{response.detail.worker_pid}").exists()
    harness.close()
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_live_shutdown_failure_preserves_report_and_parent_cleanup() -> None:
    existing_children = {process.pid for process in multiprocessing.active_children()}
    observer = _RssResourceObserver()
    harness = _start_rss_test_coordinator(
        entrypoint_options=_RssCoordinatorEntrypointOptions(
            shutdown_fault_plan=_RssFaultPlan(
                faults=(
                    _RssInjectedFault(
                        action="coordinator_command_receive_close",
                        timing="after",
                        exception_kind="keyboard_interrupt",
                    ),
                )
            )
        ),
        observer=observer,
    )
    with pytest.raises(_RssParentLifecycleFailure) as captured:
        harness.close()
    primary = captured.value
    assert (primary.phase, primary.code) == ("cleanup", "cleanup_failure")
    assert primary.reported_shutdown_failure is not None
    assert primary.reported_shutdown_failure.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action="coordinator_command_receive_close",
            exception_kind="keyboard_interrupt",
        ),
    )
    assert primary.secondary_failures == primary.reported_shutdown_failure.secondary_failures
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_live_module_fixture_teardown_survives_first_endpoint_interrupt() -> None:
    process_context = multiprocessing.get_context("spawn")
    existing_children = {process.pid for process in multiprocessing.active_children()}
    command_receiving, command_sending = process_context.Pipe(duplex=False)
    response_receiving, response_sending = process_context.Pipe(duplex=False)
    process = process_context.Process(
        target=_rss_coordinator_entrypoint,
        args=(command_receiving, response_sending),
    )
    observer = _RssResourceObserver()
    observer.observe(
        process,
        (
            command_receiving,
            command_sending,
            response_receiving,
            response_sending,
        ),
    )
    resources = _RssCoordinatorOwnedResources(
        process=process,
        command_receiving=command_receiving,
        command_sending=command_sending,
        response_receiving=response_receiving,
        response_sending=response_sending,
    )
    process.start()
    primary = _cleanup_rss_coordinator_resources(
        resources,
        _RssLifecycleController(
            _RssFaultPlan(
                faults=(
                    _RssInjectedFault(
                        action="coordinator_response_send_close",
                        timing="after",
                        exception_kind="keyboard_interrupt",
                    ),
                )
            )
        ),
    )
    assert primary is not None
    with pytest.raises(_RssParentLifecycleFailure) as captured:
        raise primary
    assert captured.value is primary
    assert primary.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action="coordinator_response_send_close",
            exception_kind="keyboard_interrupt",
        ),
    )
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_live_worker_first_endpoint_close_interrupt_has_no_leak() -> None:
    process_context = multiprocessing.get_context("spawn")
    existing_children = {process.pid for process in multiprocessing.active_children()}
    observer = _RssResourceObserver()
    with pytest.raises(_RssLaunchFailure) as captured:
        _launch_rss_worker(
            process_context,
            _rss_wire_bytes(_RssProbeCommand(job_identity="first_endpoint_interrupt")),
            _RssWorkerLaunchOptions(
                fault_plan=_RssFaultPlan(
                    faults=(
                        _RssInjectedFault(
                            action="child_command_receive_close",
                            timing="after",
                            exception_kind="keyboard_interrupt",
                        ),
                    )
                )
            ),
            observer,
        )
    primary = captured.value
    assert (primary.phase, primary.code) == ("cleanup", "cleanup_failure")
    assert primary.worker_pid is not None
    assert primary.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action="child_command_receive_close",
            exception_kind="keyboard_interrupt",
        ),
    )
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


def test_rss_unpatched_worker_teardown_closes_every_owned_resource() -> None:
    process_context = multiprocessing.get_context("spawn")
    observer = _RssResourceObserver()
    existing_children = {process.pid for process in multiprocessing.active_children()}
    _launcher_rss, response = _launch_rss_worker(
        process_context,
        _rss_wire_bytes(_RssProbeCommand(job_identity="resource_teardown_probe")),
        observer=observer,
    )
    assert isinstance(response, _RssWorkerProbeSuccess)
    assert observer.process is not None
    assert all(connection.closed for connection in observer.connections)
    with pytest.raises(ValueError, match="process object is closed"):
        observer.process.is_alive()
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


@pytest.mark.parametrize("action", _RSS_LIFECYCLE_ACTIONS)
@pytest.mark.parametrize("timing", ("before", "after"))
@pytest.mark.parametrize("exception_kind", ("oserror", "keyboard_interrupt"))
def test_rss_lifecycle_fault_matrix_is_typed_and_phase_exact(
    action: _RssLifecycleAction,
    timing: _RssFaultTiming,
    exception_kind: _RssInjectedExceptionKind,
) -> None:
    existing_children = {process.pid for process in multiprocessing.active_children()}
    primary = _exercise_rss_lifecycle_fault(action, timing, exception_kind)
    try:
        raise primary
    except _RssLaunchFailure as captured:
        assert captured is primary
        assert not action.startswith("shutdown_")
        if action == "process_start" and timing == "before":
            assert captured.phase == "process_start"
            assert captured.code == "start_failure"
            assert captured.worker_pid is None
        elif action == "process_start":
            assert captured.phase == "cleanup"
            assert captured.code == "cleanup_failure"
            assert captured.worker_pid is not None
        elif action == "command_send":
            assert (captured.phase, captured.code) == (
                "worker_receive",
                "missing_evidence",
            )
        elif action in ("response_poll", "response_receive", "response_decode"):
            assert (captured.phase, captured.code) == (
                "worker_receive",
                "invalid_evidence",
            )
        elif action == "process_join":
            assert (captured.phase, captured.code) == ("worker_exit", "timeout")
        elif action == "exit_status":
            assert (captured.phase, captured.code) == (
                "worker_exit",
                "nonzero_exit",
            )
        else:
            assert (captured.phase, captured.code) == (
                "trailing_ipc",
                "trailing_evidence",
            )
        assert captured.secondary_failures == ()
    except _RssParentLifecycleFailure as captured:
        assert captured is primary
        assert action.startswith("shutdown_")
        assert captured.secondary_failures == ()
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


@pytest.mark.parametrize(
    "action",
    (
        "child_terminate",
        "child_reap_join",
        "child_kill",
        "child_kill_join",
        "coordinator_terminate",
        "coordinator_reap_join",
        "coordinator_kill",
        "coordinator_kill_join",
    ),
)
@pytest.mark.parametrize("timing", ("before", "after"))
@pytest.mark.parametrize("exception_kind", ("oserror", "keyboard_interrupt"))
def test_rss_cleanup_real_reap_action_faults_leave_no_live_process(
    action: _RssCleanupAction,
    timing: _RssFaultTiming,
    exception_kind: _RssInjectedExceptionKind,
) -> None:
    process_context = multiprocessing.get_context("spawn")
    existing_children = {process.pid for process in multiprocessing.active_children()}
    prerequisite_action: _RssCleanupAction | None = None
    if action in (
        "child_kill",
        "child_kill_join",
        "coordinator_kill",
        "coordinator_kill_join",
    ):
        prerequisite_action = (
            "child_terminate" if action.startswith("child_") else "coordinator_terminate"
        )
    prerequisite_faults: tuple[_RssInjectedFault, ...] = ()
    if prerequisite_action is not None:
        prerequisite_faults = (
            _RssInjectedFault(
                action=prerequisite_action,
                timing="before",
                exception_kind="oserror",
            ),
        )
    fault_plan = _RssFaultPlan(
        faults=(
            *prerequisite_faults,
            _RssInjectedFault(
                action=action,
                timing=timing,
                exception_kind=exception_kind,
            ),
        )
    )
    observer = _RssResourceObserver()
    if action.startswith("child_"):
        with pytest.raises(_RssLaunchFailure) as captured:
            _launch_rss_worker(
                process_context,
                _rss_wire_bytes(_RssProbeCommand(job_identity=f"cleanup_{action}")),
                _RssWorkerLaunchOptions(
                    fault_plan=_RssFaultPlan(
                        faults=(
                            _RssInjectedFault(
                                action="response_poll",
                                timing="before",
                                exception_kind="oserror",
                            ),
                            *fault_plan.faults,
                        )
                    )
                ),
                observer,
            )
        primary: _RssSupervisionFailure = captured.value
    else:
        command_receiving, command_sending = process_context.Pipe(duplex=False)
        response_receiving, response_sending = process_context.Pipe(duplex=False)
        process = process_context.Process(
            target=_rss_coordinator_entrypoint,
            args=(command_receiving, response_sending),
        )
        observer.observe(
            process,
            (
                command_receiving,
                command_sending,
                response_receiving,
                response_sending,
            ),
        )
        resources = _RssCoordinatorOwnedResources(
            process=process,
            command_receiving=command_receiving,
            command_sending=command_sending,
            response_receiving=response_receiving,
            response_sending=response_sending,
        )
        process.start()
        coordinator_primary = _cleanup_rss_coordinator_resources(
            resources,
            _RssLifecycleController(fault_plan),
        )
        assert coordinator_primary is not None
        primary = coordinator_primary
    expected_failures: tuple[_RssCleanupSecondaryFailure, ...] = (
        ()
        if prerequisite_action is None
        else (
            _RssCleanupSecondaryFailure(
                action=prerequisite_action,
                exception_kind="oserror",
            ),
        )
    ) + (_RssCleanupSecondaryFailure(action=action, exception_kind=exception_kind),)
    assert primary.secondary_failures == expected_failures
    try:
        raise primary
    except (_RssLaunchFailure, _RssParentLifecycleFailure) as reraised:
        assert reraised is primary
    _assert_rss_observer_closed(observer)
    assert {process.pid for process in multiprocessing.active_children()} == existing_children


@pytest.mark.parametrize("action", _RSS_CLEANUP_ACTIONS)
@pytest.mark.parametrize("timing", ("before", "after"))
@pytest.mark.parametrize("exception_kind", ("oserror", "keyboard_interrupt"))
def test_rss_cleanup_fault_matrix_preserves_order_and_continues(
    action: _RssCleanupAction,
    timing: _RssFaultTiming,
    exception_kind: _RssInjectedExceptionKind,
) -> None:
    controller = _RssLifecycleController(
        _RssFaultPlan(
            faults=(
                _RssInjectedFault(
                    action=action,
                    timing=timing,
                    exception_kind=exception_kind,
                ),
            )
        )
    )
    collector = _RssCleanupCollector(controller)
    completed: list[_RssCleanupAction] = []
    continuation_action: _RssCleanupAction = (
        "coordinator_response_send_close"
        if action != "coordinator_response_send_close"
        else "child_command_receive_close"
    )
    collector.attempt(action, lambda: completed.append(action))
    collector.attempt(
        continuation_action,
        lambda: completed.append(continuation_action),
    )
    assert collector.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action=action,
            exception_kind=exception_kind,
        ),
    )
    if timing == "before":
        assert completed == [continuation_action]
    else:
        assert completed == [action, continuation_action]


def test_rss_post_real_close_faults_preserve_primary_and_close_resources() -> None:
    process_context = multiprocessing.get_context("spawn")
    receiving, sending = process_context.Pipe(duplex=False)
    process = process_context.Process(target=_rss_exit_immediately)
    coordinator_process = process_context.Process(target=_rss_exit_immediately)
    process.start()
    coordinator_process.start()
    process.join(_RSS_REAP_TIMEOUT_SECONDS)
    coordinator_process.join(_RSS_REAP_TIMEOUT_SECONDS)
    assert not process.is_alive()
    assert not coordinator_process.is_alive()
    primary = _rss_launcher_failure("worker_receive", "timeout", 1, process.pid or 1)
    controller = _RssLifecycleController(
        _RssFaultPlan(
            faults=(
                _RssInjectedFault(
                    action="child_process_close",
                    timing="after",
                    exception_kind="oserror",
                ),
                _RssInjectedFault(
                    action="coordinator_process_close",
                    timing="after",
                    exception_kind="keyboard_interrupt",
                ),
                _RssInjectedFault(
                    action="child_evidence_receive_close",
                    timing="after",
                    exception_kind="oserror",
                ),
            )
        )
    )
    cleanup = _RssCleanupCollector(controller)
    cleanup.attempt("child_process_close", process.close)
    cleanup.attempt("coordinator_process_close", coordinator_process.close)
    cleanup.attempt(
        "child_evidence_receive_close",
        lambda: _close_rss_connection(receiving),
    )
    cleanup.attempt(
        "child_evidence_send_close",
        lambda: _close_rss_connection(sending),
    )
    primary.attach_secondary_failures(cleanup.secondary_failures)
    with pytest.raises(_RssLaunchFailure) as captured:
        raise primary
    assert captured.value is primary
    assert captured.value.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action="child_process_close",
            exception_kind="oserror",
        ),
        _RssCleanupSecondaryFailure(
            action="coordinator_process_close",
            exception_kind="keyboard_interrupt",
        ),
        _RssCleanupSecondaryFailure(
            action="child_evidence_receive_close",
            exception_kind="oserror",
        ),
    )
    assert receiving.closed
    assert sending.closed
    with pytest.raises(ValueError, match="process object is closed"):
        process.is_alive()
    with pytest.raises(ValueError, match="process object is closed"):
        coordinator_process.is_alive()


@pytest.mark.parametrize("action", _RSS_POST_REAL_CLOSE_ACTIONS)
@pytest.mark.parametrize("exception_kind", ("oserror", "keyboard_interrupt"))
def test_rss_every_close_fault_occurs_after_one_real_close_and_continues_cleanup(
    action: _RssCleanupAction,
    exception_kind: _RssInjectedExceptionKind,
) -> None:
    process_context = multiprocessing.get_context("spawn")
    existing_children = {process.pid for process in multiprocessing.active_children()}
    fault_plan = _RssFaultPlan(
        faults=(
            _RssInjectedFault(
                action=action,
                timing="after",
                exception_kind=exception_kind,
            ),
        )
    )
    observer = _RssResourceObserver()
    if action.startswith("child_"):
        with pytest.raises(_RssLaunchFailure) as captured:
            _launch_rss_worker(
                process_context,
                _rss_wire_bytes(_RssProbeCommand(job_identity=f"close_{action}")),
                _RssWorkerLaunchOptions(fault_plan=fault_plan),
                observer,
            )
        primary: _RssSupervisionFailure = captured.value
    else:
        command_receiving, command_sending = process_context.Pipe(duplex=False)
        response_receiving, response_sending = process_context.Pipe(duplex=False)
        process = process_context.Process(
            target=_rss_coordinator_entrypoint,
            args=(command_receiving, response_sending),
        )
        resources = _RssCoordinatorOwnedResources(
            process=process,
            command_receiving=command_receiving,
            command_sending=command_sending,
            response_receiving=response_receiving,
            response_sending=response_sending,
        )
        observer.observe(
            process,
            (
                command_receiving,
                command_sending,
                response_receiving,
                response_sending,
            ),
        )
        process.start()
        coordinator_primary = _cleanup_rss_coordinator_resources(
            resources,
            _RssLifecycleController(fault_plan),
        )
        assert coordinator_primary is not None
        primary = coordinator_primary
    with pytest.raises((_RssLaunchFailure, _RssParentLifecycleFailure)) as reraised:
        raise primary
    assert reraised.value is primary
    assert primary.secondary_failures == (
        _RssCleanupSecondaryFailure(
            action=action,
            exception_kind=exception_kind,
        ),
    )
    _assert_rss_observer_closed(observer)
    assert {child.pid for child in multiprocessing.active_children()} == existing_children


def test_rss_post_real_close_matrix_covers_every_named_close_action() -> None:
    assert _RSS_POST_REAL_CLOSE_ACTIONS == tuple(
        action for action in _RSS_CLEANUP_ACTIONS if action.endswith("close")
    )


@pytest.mark.parametrize(
    ("behavior", "failure_phase", "failure_code"),
    (
        ("oversized_response", "worker_receive", "invalid_evidence"),
        ("missing_record", "worker_receive", "missing_evidence"),
        ("ordinary_two_records", "trailing_ipc", "trailing_evidence"),
        ("ordinary_eof_after_record", "worker_receive", "missing_evidence"),
        ("shutdown_trailing_record", "trailing_ipc", "trailing_evidence"),
    ),
)
def test_rss_parent_rejects_oversized_eof_and_trailing_coordinator_records(
    behavior: _RssCoordinatorResponseBehavior,
    failure_phase: _RssFailurePhase,
    failure_code: _RssFailureCode,
) -> None:
    failure = _exercise_rss_coordinator_response_mutant(behavior)
    assert failure.phase == failure_phase
    assert failure.code == failure_code
    assert failure.secondary_failures == ()


def _integration_config(
    *,
    grid_size: int = 6,
    step_count: int = 2,
    time_step: float = 0.0005,
) -> FixedStepIntegrationConfig:
    return FixedStepIntegrationConfig(
        grid_size=grid_size,
        viscosity=0.01,
        side_length=1.0,
        seed=20260904,
        active_bandwidth=None,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
        final_time=step_count * time_step,
        time_step=time_step,
        step_count=step_count,
    )


def _trajectory_context(config: FixedStepIntegrationConfig) -> G2TrajectoryContext:
    numerator, denominator = config.time_step.as_integer_ratio()
    return G2TrajectoryContext(
        grid_size=config.grid_size,
        viscosity=config.viscosity,
        final_time=config.final_time,
        time_step=config.time_step,
        time_step_numerator=numerator,
        time_step_denominator=denominator,
        step_count=config.step_count,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=config.active_bandwidth,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
        integrator="fixed-step-integrating-factor-rk4",
        domain="unit-periodic-box",
        fourier_normalization="forward-divide-N-cubed-inverse-multiply-N-cubed",
        nonlinearity="rotational-leray-u-cross-curl-u",
        projection="fourier-leray-zero-mean",
        dealiasing="strict-componentwise-abs-k-less-than-N-over-3",
    )


def _dense_field(config: FixedStepIntegrationConfig, seed: int = 11) -> FourierVelocityField:
    operators = SpectralOperators(config)
    generator = np.random.Generator(np.random.PCG64(seed))
    physical = generator.standard_normal(operators.velocity_shape, dtype=np.float64)
    field = operators.project(operators.forward(physical)) * 1.0e-4
    canonical = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _tiny_one_sided_field(config: FixedStepIntegrationConfig) -> FourierVelocityField:
    field = np.zeros((3,) + (config.grid_size,) * 3, dtype=np.dtype("<c16"), order="C")
    field[1, 1, 0, 0] = 1.0e-16
    return field


def _n24_role_field(config: FixedStepIntegrationConfig, seed: int) -> FourierVelocityField:
    operators = SpectralOperators(config)
    generator = np.random.Generator(np.random.PCG64(seed))
    physical = generator.standard_normal((3, 24, 24, 24), dtype=np.float64)
    field = operators.project(operators.forward(physical)) * 1.0e-4
    canonical = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _on_manifold(
    config: FixedStepIntegrationConfig,
    field: FourierVelocityField,
    target: float,
) -> FourierVelocityField:
    operators = SpectralOperators(config)
    projected = operators.project(field)
    curl = operators.curl_hat(projected)
    measured = 0.5 * operators.energy_inner_product(curl, curl)
    normalized = operators.project(np.sqrt(target / measured) * projected)
    canonical = np.array(normalized, dtype=np.dtype("<c16"), order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _test_canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _local_packet2_reverse(
    integration: G2AdjointIntegrationConfig,
    states: tuple[FourierVelocityField, ...],
    terminal_covector: FourierVelocityField,
) -> tuple[FourierVelocityField, _ReverseDigestOracle]:
    integrator = FixedStepIntegratingFactorRK4(integration)
    incoming = np.array(terminal_covector, dtype=np.dtype("<c16"), order="C", copy=True)
    records: list[tuple[StepIndex, Sha256Digest, Sha256Digest, Sha256Digest]] = []
    for step in range(integration.step_count - 1, -1, -1):
        incoming_digest = sha256(memoryview(incoming).cast("B")).hexdigest()
        (recomputed, initial_covector), _ = integrator.step_with_adjoint(states[step], incoming)
        recomputed = _test_canonical_field(recomputed)
        assert memoryview(recomputed).cast("B") == memoryview(states[step + 1]).cast("B"), (
            "local Packet2 oracle recomputed a changed accepted endpoint"
        )
        incoming = _test_canonical_field(initial_covector)
        records.append(
            (
                step,
                sha256(memoryview(recomputed).cast("B")).hexdigest(),
                incoming_digest,
                sha256(memoryview(incoming).cast("B")).hexdigest(),
            )
        )
    return incoming, tuple(records)


@pytest.fixture(scope="module")
def gate8b_parity_oracle() -> _Gate8BParityOracle:
    frozen = sealed_gate8b.frozen_g2_adjoint_config()
    integration = frozen.integrations[1]
    gate8a_fields, fixture_fields = sealed_gate8b.build_g2_adjoint_fixture_members(frozen)
    by_name = {name: field for name, field in gate8a_fields}
    initial = by_name["nonlinear_initial_hat"]
    direction = by_name["nonlinear_direction_hat"]
    forward = sealed_gate8b.integrate_forward_trajectory(integration, initial, direction)
    terminal_covector = sealed_gate8b.terminal_enstrophy_covector(
        SpectralOperators(integration),
        forward.states[-1],
    )
    reverse = sealed_gate8b.reverse_trajectory(
        integration,
        forward,
        terminal_covector,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        "packet2_parity",
    )
    packet2_initial_covector, packet2_reverse = _local_packet2_reverse(
        integration,
        forward.states,
        terminal_covector,
    )
    reprojected_terminal_covector = _test_canonical_field(
        SpectralOperators(integration).project(terminal_covector)
    )
    probe = {name: field for name, _, field in fixture_fields}["connected_rank_three_probe_hat"]
    return (
        integration,
        initial,
        direction,
        probe,
        forward.states[-1],
        terminal_covector,
        packet2_initial_covector,
        packet2_reverse,
        reverse.covectors[0],
        reprojected_terminal_covector,
    )


def test_checkpoint_schedule_uses_frozen_formulas() -> None:
    production = build_checkpoint_schedule(
        24,
        144,
        G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
    )
    calibration = build_checkpoint_schedule(
        32,
        80,
        G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=9,
        ),
    )

    assert production.checkpoint_stride == 12
    assert production.indices == tuple(range(0, 145, 12))
    assert production.checkpoint_count == 13
    assert production.field_bytes == 663_552
    assert production.comparison_chunk_bytes == 331_776
    assert production.checkpoint_disk_bytes == 8_626_176
    assert production.historical_ceiling_bytes == 8_957_952
    assert calibration.indices == (0, 9, 18, 27, 36, 45, 54, 63, 72, 80)


def test_checkpoint_schedule_rejects_unregistered_or_oversized_stride() -> None:
    with pytest.raises(ValidationError, match="not registered"):
        build_checkpoint_schedule(
            24,
            16,
            G2CalibrationCheckpointPolicy(
                policy_kind="explicit_calibration",
                checkpoint_stride=3,
            ),
        )
    with pytest.raises(ValidationError, match="must not exceed"):
        build_checkpoint_schedule(
            24,
            16,
            G2CalibrationCheckpointPolicy(
                policy_kind="explicit_calibration",
                checkpoint_stride=17,
            ),
        )


@pytest.mark.parametrize(
    ("grid_size", "step_count", "stride"),
    ((32, 80, 1), (32, 80, 9), (32, 80, 80), (24, 16, 4), (24, 64, 8), (24, 144, 12)),
)
def test_every_registered_calibration_schedule_matches_independent_arithmetic(
    grid_size: int,
    step_count: int,
    stride: int,
) -> None:
    schedule = build_checkpoint_schedule(
        grid_size,
        step_count,
        G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=stride,
        ),
    )
    expected_indices = tuple(sorted({0, *range(stride, step_count + 1, stride), step_count}))
    expected_count = (step_count + stride - 1) // stride + 1
    field_bytes = 3 * grid_size**3 * 16
    comparison_bytes = min(field_bytes // 2, 1_048_576)

    assert schedule.indices == expected_indices
    assert schedule.checkpoint_count == expected_count
    assert schedule.checkpoint_disk_bytes == expected_count * field_bytes
    assert schedule.historical_ceiling_bytes == (stride + 1) * field_bytes + comparison_bytes


@pytest.mark.parametrize("step_count", (1, 2, 3, 15, 16, 17, 80, 144))
def test_production_schedule_uses_independent_ceiling_square_root(step_count: int) -> None:
    schedule = build_checkpoint_schedule(
        24,
        step_count,
        G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
    )
    expected_stride = int(np.ceil(np.sqrt(step_count)))

    assert schedule.checkpoint_stride == expected_stride
    assert schedule.indices == tuple(
        sorted({0, *range(expected_stride, step_count + 1, expected_stride), step_count})
    )


def test_trajectory_digest_binds_every_forward_map_literal() -> None:
    context = _trajectory_context(_integration_config())
    original = context.digest
    changed_time_step = np.nextafter(context.time_step, np.inf)
    numerator, denominator = changed_time_step.as_integer_ratio()
    changed = G2TrajectoryContext.model_validate(
        {
            **context.model_dump(),
            "time_step": changed_time_step,
            "time_step_numerator": numerator,
            "time_step_denominator": denominator,
        }
    )

    assert changed.digest != original
    for field, hostile in (
        ("integrator", "other-integrator"),
        ("domain", "other-domain"),
        ("fourier_normalization", "other-normalization"),
        ("nonlinearity", "other-nonlinearity"),
        ("projection", "other-projection"),
        ("dealiasing", "other-dealiasing"),
    ):
        with pytest.raises(ValidationError):
            G2TrajectoryContext.model_validate({**context.model_dump(), field: hostile})


@pytest.mark.parametrize("tolerance_field", ("absolute_tolerance", "relative_tolerance"))
def test_trajectory_context_rejects_structure_tolerance_drift(
    tolerance_field: str,
) -> None:
    context = _trajectory_context(_integration_config())
    with pytest.raises(ValidationError, match="trajectory tolerance must equal 1e-12"):
        G2TrajectoryContext.model_validate(
            {
                **context.model_dump(),
                tolerance_field: float(np.nextafter(1.0e-12, np.inf)),
            }
        )


def test_relative_hermitian_gate_rejects_tiny_one_sided_mode() -> None:
    config = _integration_config(step_count=1)
    field = _tiny_one_sided_field(config)
    request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="tiny_nonhermitian_state",
        optimized_initial_field=freeze_optimizer_fourier_field(field),
    )
    physical = np.fft.ifftn(field, axes=(-3, -2, -1)) * config.grid_size**3
    reproduced_ratio = float(np.max(np.abs(physical.imag))) / float(np.max(np.abs(physical.real)))

    assert reproduced_ratio == pytest.approx(np.sqrt(3.0) / 2.0)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="Hermitian"):
            evaluate_state_only(context, request)


@pytest.mark.parametrize(
    "request_kind",
    ("state_only", "state_tangent", "objective_adjoint", "calibration_adjoint"),
)
def test_public_evaluators_revalidate_complete_request_after_consuming_call(
    request_kind: _EvaluatorRequestKind,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=1)
    field = _tiny_one_sided_field(config)
    valid_context = _trajectory_context(config)
    hostile_context = G2TrajectoryContext.model_construct(
        **{
            **valid_context.model_dump(),
            "absolute_tolerance": 1.0,
            "relative_tolerance": 1.0,
        }
    )
    frozen_field = freeze_optimizer_fourier_field(field)
    request: (
        G2StateOnlyRequest
        | G2StateTangentRequest
        | G2ObjectiveAdjointRequest
        | G2CalibrationAdjointRequest
    )
    if request_kind == "state_only":
        state_request = G2StateOnlyRequest(
            request_kind="state_only",
            trajectory_context=valid_context,
            optimized_initial_field_id="hostile_state",
            optimized_initial_field=frozen_field,
        )
        request = state_request.model_copy(update={"trajectory_context": hostile_context})
    elif request_kind == "state_tangent":
        tangent_request = G2StateTangentRequest(
            request_kind="state_tangent",
            trajectory_context=valid_context,
            optimized_initial_field_id="hostile_state",
            tangent_field_id="hostile_tangent",
            optimized_initial_field=frozen_field,
            initial_tangent=frozen_field,
        )
        request = tangent_request.model_copy(update={"trajectory_context": hostile_context})
    elif request_kind == "objective_adjoint":
        objective_request = G2ObjectiveAdjointRequest(
            request_kind="checkpointed_adjoint",
            covector_kind="objective_enstrophy",
            trajectory_context=valid_context,
            optimized_initial_field_id="hostile_state",
            optimized_initial_field=frozen_field,
            target_enstrophy=1.0,
            structure_tolerance=1.0e-12,
            checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
            scratch_directory=tmp_path / "hostile-objective",
        )
        request = objective_request.model_copy(
            update={"trajectory_context": hostile_context, "structure_tolerance": 1.0}
        )
    else:
        calibration_request = G2CalibrationAdjointRequest(
            request_kind="checkpointed_adjoint",
            covector_kind="calibration_probe",
            trajectory_context=valid_context,
            optimized_initial_field_id="hostile_state",
            optimized_initial_field=frozen_field,
            terminal_probe_id="hostile_probe",
            terminal_probe_fixture_sha256=sha256(frozen_field.to_bytes()).hexdigest(),
            terminal_probe=frozen_field,
            structure_tolerance=1.0e-12,
            checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
            scratch_directory=tmp_path / "hostile-calibration",
        )
        request = calibration_request.model_copy(
            update={"trajectory_context": hostile_context, "structure_tolerance": 1.0}
        )
    construction_calls = 0

    def reject_integrator_construction(*args: object, **kwargs: object) -> None:
        nonlocal construction_calls
        del args, kwargs
        construction_calls += 1
        raise AssertionError("integrator construction preceded complete request revalidation")

    monkeypatch.setattr(evaluator._CountingIntegrator, "__init__", reject_integrator_construction)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValidationError, match="trajectory tolerance must equal 1e-12"):
            if isinstance(request, G2StateOnlyRequest):
                evaluate_state_only(context, request)
            elif isinstance(request, G2StateTangentRequest):
                evaluate_state_tangent(context, request)
            else:
                evaluate_checkpointed_adjoint(context, request)
        ledger = context.ledger()

    assert construction_calls == 0
    assert ledger.state_only_call == int(request_kind == "state_only")
    assert ledger.state_tangent_call == int(request_kind == "state_tangent")
    assert ledger.checkpointed_adjoint_call == int(request_kind.endswith("adjoint"))
    assert not any(tmp_path.iterdir())


def test_checkpointed_request_construction_is_data_only(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    config = _integration_config()
    trajectory = _trajectory_context(config)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    calls: list[str] = []

    def reject_construction(*args: object, **kwargs: object) -> None:
        del args, kwargs
        calls.append("numerical_construction")
        raise AssertionError("request construction performed numerical work")

    monkeypatch.setattr(SpectralOperators, "__init__", reject_construction)
    monkeypatch.setattr(FixedStepIntegratingFactorRK4, "__init__", reject_construction)
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=trajectory,
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "data-only",
    )

    assert request.optimized_initial_field.to_bytes() == initial.tobytes(order="C")
    assert calls == []
    with pytest.raises(ValidationError, match="Extra inputs"):
        G2ObjectiveAdjointRequest.model_validate(
            {**request.model_dump(), "history": ()},
        )


def test_existing_scratch_root_consumes_call_without_numerical_work(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "existing-scratch"
    scratch.mkdir()
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="existing_scratch_state",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )
    numerical_calls = 0
    original_step = evaluator._CountingIntegrator.step

    def observe_step(
        integrator: evaluator._CountingIntegrator,
        state: FourierVelocityField,
    ) -> FourierVelocityField:
        nonlocal numerical_calls
        numerical_calls += 1
        return original_step(integrator, state)

    monkeypatch.setattr(evaluator._CountingIntegrator, "step", observe_step)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(FileExistsError, match="must not already exist"):
            evaluate_checkpointed_adjoint(context, request)
        ledger = context.ledger()

    assert ledger.checkpointed_adjoint_call == 1
    assert numerical_calls == 0
    assert tuple(scratch.iterdir()) == ()


def test_state_only_evaluation_binds_terminal_objective_and_counts() -> None:
    config = _integration_config()
    initial = _dense_field(config)
    request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_state_only(context, request)

    assert (
        result.objective.optimized_initial_sha256 == sha256(initial.tobytes(order="C")).hexdigest()
    )
    assert (
        result.objective.terminal_state_sha256
        == sha256(result.terminal_state.to_bytes()).hexdigest()
    )
    assert result.operation_trace.transforms.observed_forward_fft == 4 * config.step_count
    assert result.operation_trace.transforms.observed_inverse_fft == 8 * config.step_count + 2
    assert result.job_ledger.state_only_call == 1


def test_state_tangent_evaluation_uses_exact_counted_path() -> None:
    config = _integration_config()
    initial = _dense_field(config)
    tangent = _dense_field(config, seed=12)
    request = G2StateTangentRequest(
        request_kind="state_tangent",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        tangent_field_id="initial_tangent",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        initial_tangent=freeze_optimizer_fourier_field(tangent),
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_state_tangent(context, request)

    assert result.operation_trace.transforms.observed_forward_fft == 8 * config.step_count
    assert result.operation_trace.transforms.observed_inverse_fft == 24 * config.step_count + 4
    assert result.job_ledger.state_tangent_call == 1


def test_underlying_numpy_fft_calls_equal_typed_state_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _dense_field(config)
    request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="fft_spy_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
    )
    observed = {"forward": 0, "inverse": 0}
    original_forward = np.fft.fftn
    original_inverse = np.fft.ifftn

    def count_forward(
        field: FourierVelocityField,
        axes: tuple[int, ...],
    ) -> FourierVelocityField:
        observed["forward"] += 1
        return original_forward(field, axes=axes)

    def count_inverse(
        field: FourierVelocityField,
        axes: tuple[int, ...],
    ) -> FourierVelocityField:
        observed["inverse"] += 1
        return original_inverse(field, axes=axes)

    monkeypatch.setattr(np.fft, "fftn", count_forward)
    monkeypatch.setattr(np.fft, "ifftn", count_inverse)
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_state_only(context, request)

    assert observed == {
        "forward": result.operation_trace.transforms.observed_forward_fft,
        "inverse": result.operation_trace.transforms.observed_inverse_fft,
    }


def test_job_ledger_accumulates_mutually_exclusive_public_calls() -> None:
    config = _integration_config(step_count=1)
    initial = freeze_optimizer_fourier_field(_dense_field(config))
    state_request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="ledger_state",
        optimized_initial_field=initial,
    )
    tangent_request = G2StateTangentRequest(
        request_kind="state_tangent",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="ledger_state",
        tangent_field_id="ledger_tangent",
        optimized_initial_field=initial,
        initial_tangent=freeze_optimizer_fourier_field(_dense_field(config, seed=12)),
    )

    with G2OptimizerEvaluatorContext() as context:
        first = evaluate_state_only(context, state_request)
        second = evaluate_state_tangent(context, tangent_request)

    assert first.job_ledger.model_dump() == {
        "state_only_call": 1,
        "state_tangent_call": 0,
        "checkpointed_adjoint_call": 0,
        "diagnostic_call": 0,
    }
    assert second.job_ledger.model_dump() == {
        "state_only_call": 1,
        "state_tangent_call": 1,
        "checkpointed_adjoint_call": 0,
        "diagnostic_call": 0,
    }


def test_checkpointed_objective_adjoint_is_durable_bounded_and_counted(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "objective-adjoint"
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    assert result.covector_kind == "objective_enstrophy"
    assert result.operation_trace.transforms.observed_forward_fft == 20 * config.step_count
    assert result.operation_trace.transforms.observed_inverse_fft == 36 * config.step_count + 4
    assert result.storage.maximum_live_accepted_states <= 3
    assert tuple(path.name for path in scratch.iterdir()) == ("adjoint-result.json",)
    assert result.accepted_envelope.payload.objective_gradient


def test_exact_reconstructed_result_uses_original_capability_until_next_consume(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "capability-adjoint",
    )

    with G2OptimizerEvaluatorContext() as context:
        adjoint = evaluate_checkpointed_adjoint(context, request)
        assert adjoint.covector_kind == "objective_enstrophy"
        geometry_request = G2OptimizerFixedEnstrophyGeometryRequest(
            request_kind="optimizer_fixed_enstrophy_geometry",
            adjoint_result=adjoint,
            metric=G2ProductionH1Metric(metric_kind="h1", length_scale=1.0 / (2.0 * np.pi)),
            structure_tolerance=1.0e-12,
        )
        geometry = evaluate_optimizer_fixed_enstrophy_geometry(context, geometry_request)
        copied_request = geometry_request.model_copy(
            update={"adjoint_result": adjoint.model_copy()}
        )
        copied_geometry = evaluate_optimizer_fixed_enstrophy_geometry(context, copied_request)
        constructed = type(adjoint).model_construct(
            **{name: getattr(adjoint, name) for name in type(adjoint).model_fields}
        )
        constructed_request = geometry_request.model_copy(update={"adjoint_result": constructed})
        constructed_geometry = evaluate_optimizer_fixed_enstrophy_geometry(
            context,
            constructed_request,
        )
        hostile_capabilities = (
            adjoint.model_copy(update={"capability": G2AdjointCapability()}),
            adjoint.model_copy(update={"capability": copy(adjoint.capability)}),
            adjoint.model_copy(update={"capability": object.__new__(G2AdjointCapability)}),
        )
        for hostile in hostile_capabilities:
            hostile_request = geometry_request.model_copy(update={"adjoint_result": hostile})
            with pytest.raises(ValueError, match="not registered"):
                evaluate_optimizer_fixed_enstrophy_geometry(context, hostile_request)
        changed_file_digest: Sha256Digest = "f" * 64
        changed_payload_digest: Sha256Digest = "e" * 64
        for payload_digest, file_digest in (
            (adjoint.accepted_envelope.payload_sha256, changed_file_digest),
            (changed_payload_digest, adjoint.accepted_file_sha256),
        ):
            with pytest.raises(ValueError, match="not registered"):
                context.require_capability(
                    adjoint.capability,
                    payload_digest,
                    file_digest,
                )
        digest_mutants = (
            adjoint.model_copy(update={"accepted_file_sha256": changed_file_digest}),
            adjoint.model_copy(
                update={
                    "accepted_envelope": adjoint.accepted_envelope.model_copy(
                        update={"payload_sha256": changed_payload_digest}
                    )
                }
            ),
        )
        for mutant in digest_mutants:
            mutant_request = geometry_request.model_copy(update={"adjoint_result": mutant})
            with pytest.raises(ValueError):
                evaluate_optimizer_fixed_enstrophy_geometry(context, mutant_request)

        context.consume("state_only")
        for invalidated_request in (geometry_request, copied_request, constructed_request):
            with pytest.raises(ValueError, match="not registered"):
                evaluate_optimizer_fixed_enstrophy_geometry(context, invalidated_request)

    assert geometry.diagnostic_geometry.target_relative_error <= 1.0e-12
    assert (
        copied_geometry.diagnostic_geometry.projected_tangent.to_bytes()
        == geometry.diagnostic_geometry.projected_tangent.to_bytes()
    )
    assert (
        constructed_geometry.diagnostic_geometry.projected_tangent.to_bytes()
        == geometry.diagnostic_geometry.projected_tangent.to_bytes()
    )
    with pytest.raises(RuntimeError, match="not active"):
        evaluate_optimizer_fixed_enstrophy_geometry(context, geometry_request)
    with G2OptimizerEvaluatorContext() as foreign_context:
        with pytest.raises(ValueError, match="not registered"):
            foreign_context.require_capability(
                adjoint.capability,
                adjoint.accepted_envelope.payload_sha256,
                adjoint.accepted_file_sha256,
            )


def test_capability_registration_rolls_back_on_post_registration_interruption(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "registration-interruption",
    )
    captured: list[tuple[G2AdjointCapability, Sha256Digest, Sha256Digest]] = []

    with G2OptimizerEvaluatorContext() as context:
        original_commit = context._commit_adjoint_result

        def interrupt_after_commit(
            result: G2ObjectiveAdjointResult | G2CalibrationAdjointResult,
        ) -> None:
            original_commit(result)
            captured.append(
                (
                    result.capability,
                    result.accepted_envelope.payload_sha256,
                    result.accepted_file_sha256,
                )
            )
            raise KeyboardInterrupt

        monkeypatch.setattr(context, "_commit_adjoint_result", interrupt_after_commit)
        with pytest.raises(KeyboardInterrupt):
            evaluate_checkpointed_adjoint(context, request)
        capability, payload_sha, file_sha = captured[0]
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(capability, payload_sha, file_sha)


def test_one_shot_manual_capability_forgery_is_rejected() -> None:
    payload_sha: Sha256Digest = "0" * 64
    file_sha: Sha256Digest = "1" * 64

    assert "note_registry_clean" not in dir(G2OptimizerEvaluatorContext)
    assert "register_capability" not in dir(G2OptimizerEvaluatorContext)
    with G2OptimizerEvaluatorContext() as context:
        context.consume("checkpointed_adjoint")
        forged = G2AdjointCapability()
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(forged, payload_sha, file_sha)

    with G2OptimizerEvaluatorContext() as foreign_context:
        with pytest.raises(ValueError, match="not registered"):
            foreign_context.require_capability(forged, payload_sha, file_sha)


def _complete_test_adjoint_registry(
    context: G2OptimizerEvaluatorContext,
    configuration: evaluator._RegistryConfiguration,
) -> None:
    terminal = np.zeros(configuration.field_shape, dtype=np.dtype("<c16"), order="C")
    snapshot = freeze_optimizer_fourier_field(terminal)
    with context.backing_registry(configuration) as registry:
        reload_token = registry.register_array("terminal_state_reload", terminal)
        output_token = registry.register_output("terminal_state_output", snapshot)
        registry.require_terminal_physical_overlap(reload_token, output_token)
        registry.release(reload_token)
        registry.prepare_output_transfers(("terminal_state_output",))
        registry.transfer_output(output_token, "terminal_state_output", snapshot)
        registry.require_transfers_complete_and_empty()


def test_capability_rejects_stale_and_foreign_receipt_transplantation() -> None:
    configuration = evaluator._RegistryConfiguration(
        call_kind="checkpointed_adjoint",
        field_shape=(3, 6, 6, 6),
        field_bytes=3 * 6**3 * 16,
        comparison_chunk_bytes=(3 * 6**3 * 16) // 2,
    )

    with G2OptimizerEvaluatorContext() as source_context:
        source_context.consume("checkpointed_adjoint")
        _complete_test_adjoint_registry(source_context, configuration)
        foreign_receipt = source_context._pending_receipt
        assert foreign_receipt is not None

    with G2OptimizerEvaluatorContext() as foreign_context:
        foreign_context.consume("checkpointed_adjoint")
        foreign_context._pending_receipt = foreign_receipt
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            foreign_context._reserve_adjoint_capability()

    with G2OptimizerEvaluatorContext() as stale_context:
        stale_context.consume("checkpointed_adjoint")
        _complete_test_adjoint_registry(stale_context, configuration)
        stale_receipt = stale_context._pending_receipt
        assert stale_receipt is not None
        stale_context.consume("checkpointed_adjoint")
        stale_context._pending_receipt = stale_receipt
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            stale_context._reserve_adjoint_capability()


def test_capability_rejects_context_generation_and_call_binding_mismatch() -> None:
    configuration = evaluator._RegistryConfiguration(
        call_kind="checkpointed_adjoint",
        field_shape=(3, 6, 6, 6),
        field_bytes=3 * 6**3 * 16,
        comparison_chunk_bytes=(3 * 6**3 * 16) // 2,
    )

    with G2OptimizerEvaluatorContext() as context:
        context.consume("checkpointed_adjoint")
        current_call = context._current_call
        assert current_call is not None
        generation_mismatch = current_call.model_copy(
            update={"context_generation": evaluator._ContextGeneration()}
        )
        call_mismatch = current_call.model_copy(update={"call_identity": evaluator._CallIdentity()})
        for mismatched_call in (generation_mismatch, call_mismatch):
            with pytest.raises(RuntimeError, match="stale, foreign, or duplicated"):
                context._accept_clean_registry_exit(mismatched_call)
            assert context._pending_receipt is None

        _complete_test_adjoint_registry(context, configuration)
        receipt = context._pending_receipt
        assert receipt is not None
        context._pending_receipt = receipt.model_copy(update={"call": call_mismatch})
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            context._reserve_adjoint_capability()


def test_capability_rejects_second_reservation_from_one_clean_receipt() -> None:
    configuration = evaluator._RegistryConfiguration(
        call_kind="checkpointed_adjoint",
        field_shape=(3, 6, 6, 6),
        field_bytes=3 * 6**3 * 16,
        comparison_chunk_bytes=(3 * 6**3 * 16) // 2,
    )

    with G2OptimizerEvaluatorContext() as context:
        context.consume("checkpointed_adjoint")
        _complete_test_adjoint_registry(context, configuration)
        first_capability = context._reserve_adjoint_capability()
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            context._reserve_adjoint_capability()
        pending = context._pending_capability
        assert pending is not None
        assert pending.capability is first_capability


@pytest.mark.parametrize("call_kind", ("state_only", "state_tangent"))
def test_one_shot_nonadjoint_success_cannot_mint_capability(
    call_kind: Literal["state_only", "state_tangent"],
) -> None:
    config = _integration_config(step_count=2)
    initial = freeze_optimizer_fourier_field(_dense_field(config))

    with G2OptimizerEvaluatorContext() as context:
        if call_kind == "state_only":
            evaluate_state_only(
                context,
                G2StateOnlyRequest(
                    request_kind="state_only",
                    trajectory_context=_trajectory_context(config),
                    optimized_initial_field_id="nonadjoint_state",
                    optimized_initial_field=initial,
                ),
            )
        else:
            evaluate_state_tangent(
                context,
                G2StateTangentRequest(
                    request_kind="state_tangent",
                    trajectory_context=_trajectory_context(config),
                    optimized_initial_field_id="nonadjoint_state",
                    tangent_field_id="nonadjoint_tangent",
                    optimized_initial_field=initial,
                    initial_tangent=freeze_optimizer_fourier_field(_dense_field(config, 12)),
                ),
            )
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            context._reserve_adjoint_capability()
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(
                G2AdjointCapability(),
                "0" * 64,
                "1" * 64,
            )


def test_one_shot_clean_registry_receipt_cannot_be_reused() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )

    with G2OptimizerEvaluatorContext() as context:
        context.consume("state_only")
        with context.backing_registry(configuration):
            pass
        with pytest.raises(RuntimeError, match="duplicated"):
            with context.backing_registry(configuration):
                pass
        with pytest.raises(RuntimeError, match="lacks an exact clean receipt"):
            context._reserve_adjoint_capability()


@pytest.mark.parametrize("next_call", ("state_only", "state_tangent"))
def test_any_new_evaluator_call_invalidates_prior_completed_capability(
    tmp_path: Path,
    next_call: _EvaluatorRequestKind,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    initial_snapshot = freeze_optimizer_fourier_field(initial)
    adjoint_request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="authority_initial",
        optimized_initial_field=initial_snapshot,
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / f"authority-{next_call}",
    )

    with G2OptimizerEvaluatorContext() as context:
        adjoint = evaluate_checkpointed_adjoint(context, adjoint_request)
        assert isinstance(adjoint, G2ObjectiveAdjointResult)
        geometry_request = G2OptimizerFixedEnstrophyGeometryRequest(
            request_kind="optimizer_fixed_enstrophy_geometry",
            adjoint_result=adjoint,
            metric=G2ProductionH1Metric(metric_kind="h1", length_scale=1.0 / (2.0 * np.pi)),
            structure_tolerance=1.0e-12,
        )
        if next_call == "state_only":
            evaluate_state_only(
                context,
                G2StateOnlyRequest(
                    request_kind="state_only",
                    trajectory_context=_trajectory_context(config),
                    optimized_initial_field_id="authority_initial",
                    optimized_initial_field=initial_snapshot,
                ),
            )
        elif next_call == "state_tangent":
            evaluate_state_tangent(
                context,
                G2StateTangentRequest(
                    request_kind="state_tangent",
                    trajectory_context=_trajectory_context(config),
                    optimized_initial_field_id="authority_initial",
                    tangent_field_id="authority_tangent",
                    optimized_initial_field=initial_snapshot,
                    initial_tangent=freeze_optimizer_fourier_field(_dense_field(config, 29)),
                ),
            )
        else:
            raise AssertionError("invalid authority-invalidation test call")
        with pytest.raises(ValueError, match="not registered"):
            evaluate_optimizer_fixed_enstrophy_geometry(context, geometry_request)


def test_equal_digest_call_identities_reject_capability_cross_substitution(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="equal_digest_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "equal-digest-adjoint",
    )

    with G2OptimizerEvaluatorContext() as context:
        first = evaluate_checkpointed_adjoint(context, request)
        assert isinstance(first, G2ObjectiveAdjointResult)
        payload_sha = first.accepted_envelope.payload_sha256
        file_sha = first.accepted_file_sha256
        first_capability = first.capability
        context.consume("checkpointed_adjoint")
        configuration = evaluator._registry_configuration(request, "checkpointed_adjoint")
        terminal_reload = np.array(
            first.terminal_state.as_array(),
            dtype=np.dtype("<c16"),
            order="C",
            copy=True,
        )
        with context.backing_registry(configuration) as registry:
            reload_token = registry.register_array("terminal_state_reload", terminal_reload)
            output_token = registry.register_output(
                "terminal_state_output",
                first.terminal_state,
            )
            registry.require_terminal_physical_overlap(reload_token, output_token)
            registry.release(reload_token)
            registry.prepare_output_transfers(("terminal_state_output",))
            registry.transfer_output(
                output_token,
                "terminal_state_output",
                first.terminal_state,
            )
            registry.require_transfers_complete_and_empty()
        second_capability = context._reserve_adjoint_capability()
        second = first.model_copy(update={"capability": second_capability})
        context._commit_adjoint_result(second)

        context.require_capability(second_capability, payload_sha, file_sha)
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(first_capability, payload_sha, file_sha)
        cross_substituted = second.model_copy(update={"capability": first_capability})
        cross_request = G2OptimizerFixedEnstrophyGeometryRequest(
            request_kind="optimizer_fixed_enstrophy_geometry",
            adjoint_result=cross_substituted,
            metric=G2ProductionH1Metric(metric_kind="h1", length_scale=1.0 / (2.0 * np.pi)),
            structure_tolerance=1.0e-12,
        )
        with pytest.raises(ValueError, match="not registered"):
            evaluate_optimizer_fixed_enstrophy_geometry(context, cross_request)
        with pytest.raises(RuntimeError, match="duplicated"):
            context._commit_adjoint_result(second)


def test_public_adjoint_calls_invalidate_prior_capability_before_second_execution(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    first_request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="public_sequential_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "public-sequential-first",
    )
    second_request = first_request.model_copy(
        update={"scratch_directory": tmp_path / "public-sequential-second"}
    )
    metric = G2ProductionH1Metric(metric_kind="h1", length_scale=1.0 / (2.0 * np.pi))

    with G2OptimizerEvaluatorContext() as context:
        first = evaluate_checkpointed_adjoint(context, first_request)
        assert isinstance(first, G2ObjectiveAdjointResult)
        first_geometry_request = G2OptimizerFixedEnstrophyGeometryRequest(
            request_kind="optimizer_fixed_enstrophy_geometry",
            adjoint_result=first,
            metric=metric,
            structure_tolerance=1.0e-12,
        )
        first_geometry = evaluate_optimizer_fixed_enstrophy_geometry(
            context,
            first_geometry_request,
        )
        second = evaluate_checkpointed_adjoint(context, second_request)
        assert isinstance(second, G2ObjectiveAdjointResult)
        second_geometry_request = first_geometry_request.model_copy(
            update={"adjoint_result": second}
        )
        second_geometry = evaluate_optimizer_fixed_enstrophy_geometry(
            context,
            second_geometry_request,
        )

        with pytest.raises(ValueError, match="not registered"):
            evaluate_optimizer_fixed_enstrophy_geometry(context, first_geometry_request)
        for cross_substituted in (
            second.model_copy(update={"capability": first.capability}),
            first.model_copy(update={"capability": second.capability}),
        ):
            cross_request = first_geometry_request.model_copy(
                update={"adjoint_result": cross_substituted}
            )
            with pytest.raises(ValueError, match="not registered"):
                evaluate_optimizer_fixed_enstrophy_geometry(context, cross_request)

    assert first_request.scratch_directory != second_request.scratch_directory
    assert first.initial_covector.to_bytes() == second.initial_covector.to_bytes()
    assert (
        first_geometry.diagnostic_geometry.projected_tangent.to_bytes()
        == second_geometry.diagnostic_geometry.projected_tangent.to_bytes()
    )


def test_invalid_later_call_invalidates_prior_capability_before_validation(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    initial_snapshot = freeze_optimizer_fourier_field(initial)
    adjoint_request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="invalid_later_initial",
        optimized_initial_field=initial_snapshot,
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "invalid-later-adjoint",
    )
    invalid_request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="invalid_later_initial",
        optimized_initial_field=initial_snapshot,
    )
    object.__setattr__(invalid_request, "optimized_initial_field_id", None)

    with G2OptimizerEvaluatorContext() as context:
        adjoint = evaluate_checkpointed_adjoint(context, adjoint_request)
        assert isinstance(adjoint, G2ObjectiveAdjointResult)
        geometry_request = G2OptimizerFixedEnstrophyGeometryRequest(
            request_kind="optimizer_fixed_enstrophy_geometry",
            adjoint_result=adjoint,
            metric=G2ProductionH1Metric(metric_kind="h1", length_scale=1.0 / (2.0 * np.pi)),
            structure_tolerance=1.0e-12,
        )
        with pytest.raises(ValidationError):
            evaluate_state_only(context, invalid_request)
        with pytest.raises(ValueError, match="not registered"):
            evaluate_optimizer_fixed_enstrophy_geometry(context, geometry_request)


def test_post_registry_durability_failure_clears_pending_authority(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="post_registry_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "post-registry-failure",
    )
    original_write = evaluator._ScratchAdapter.write_atomic

    def fail_accepted_write(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        content: BinaryContent,
    ) -> None:
        if relative == "adjoint-result.json":
            raise OSError("injected post-registry durability failure")
        original_write(adapter, relative, content)

    monkeypatch.setattr(evaluator._ScratchAdapter, "write_atomic", fail_accepted_write)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="post-registry durability failure"):
            evaluate_checkpointed_adjoint(context, request)
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(
                G2AdjointCapability(),
                "0" * 64,
                "1" * 64,
            )


@pytest.mark.parametrize(
    "finalization_stage",
    (
        "registry_exit",
        "envelope_construction",
        "accepted_write",
        "precleanup_removal",
        "accepted_fsync",
        "final_inventory",
        "accepted_reread",
        "pathname_revalidation",
        "adapter_exit",
        "result_construction",
        "immutable_identity_validation",
        "digest_construction",
        "capability_commit",
    ),
)
def test_capability_finalization_faults_revoke_every_pending_binding(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    finalization_stage: evaluator._AdjointFinalizationStage,
) -> None:
    def interrupt_finalization(stage: evaluator._AdjointFinalizationStage) -> None:
        if stage == finalization_stage:
            raise KeyboardInterrupt

    monkeypatch.setattr(evaluator, "_adjoint_finalization_barrier", interrupt_finalization)
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="finalization_fault_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="finalization_fault_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / f"finalization-{finalization_stage}",
    )

    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(KeyboardInterrupt):
            evaluate_checkpointed_adjoint(context, request)
        with pytest.raises(ValueError, match="not registered"):
            context.require_capability(
                G2AdjointCapability(),
                "0" * 64,
                "1" * 64,
            )


def test_calibration_probe_keeps_nonobjective_role(tmp_path: Path) -> None:
    config = _integration_config(step_count=2)
    initial = _dense_field(config)
    probe = _dense_field(config, seed=19)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        terminal_probe_id="registered_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "calibration-adjoint",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    assert result.covector_kind == "calibration_probe"
    assert not result.accepted_envelope.payload.objective_gradient
    assert result.accepted_envelope.payload.initial_covector_role == "calibration_initial_covector"


def test_endpoint_corruption_fails_before_first_affected_adjoint_step(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "corrupt-adjoint"
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="optimized_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )
    compare_calls = 0
    adjoint_calls = 0
    original_compare = evaluator._ScratchAdapter.compare_registered_checkpoint
    original_adjoint = evaluator._CountingIntegrator.step_with_adjoint

    def corrupt_second_comparison(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        authority: evaluator._CheckpointCompareAuthority,
    ) -> Sha256Digest:
        nonlocal compare_calls
        compare_calls += 1
        if compare_calls == 2:
            parent_fd, leaf = adapter._open_parent(relative)
            try:
                file_fd = os.open(leaf, os.O_RDWR | os.O_NOFOLLOW, dir_fd=parent_fd)
                try:
                    original = os.pread(file_fd, 1, 0)
                    os.pwrite(file_fd, bytes((original[0] ^ 1,)), 0)
                    os.fsync(file_fd)
                finally:
                    os.close(file_fd)
            finally:
                os.close(parent_fd)
        return original_compare(adapter, relative, authority)

    def observe_adjoint(
        integrator: evaluator._CountingIntegrator,
        state: FourierVelocityField,
        covector: FourierVelocityField,
    ) -> object:
        nonlocal adjoint_calls
        adjoint_calls += 1
        return original_adjoint(integrator, state, covector)

    monkeypatch.setattr(
        evaluator._ScratchAdapter,
        "compare_registered_checkpoint",
        corrupt_second_comparison,
    )
    monkeypatch.setattr(evaluator._CountingIntegrator, "step_with_adjoint", observe_adjoint)

    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="endpoint changed raw bytes"):
            evaluate_checkpointed_adjoint(context, request)

    assert adjoint_calls == 0
    assert not (scratch / "adjoint-result.json").exists()
    assert (scratch / "adjoint-failure.json").is_file()
    failure = G2DeterministicAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert failure.phase == "manifest_endpoint_validation"
    assert failure.progress.forward_step == config.step_count
    assert failure.progress.segment_left == 0
    assert failure.progress.segment_right == config.step_count
    assert failure.progress.reverse_step is None
    assert failure.operation_trace.forward_steps == config.step_count
    assert failure.operation_trace.reverse_steps == 0
    with pytest.raises(ValidationError, match="append-only event prefix"):
        G2DeterministicAdjointFailure.model_validate(
            {
                **failure.model_dump(),
                "operation_trace": {
                    **failure.operation_trace.model_dump(),
                    "events": failure.operation_trace.events[:-1],
                },
            },
            strict=True,
        )


def test_interruption_is_operational_and_retains_truthful_partial_trace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "interrupted-adjoint"
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="interrupted_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )

    def interrupt_step(
        integrator: evaluator._CountingIntegrator,
        state: FourierVelocityField,
    ) -> FourierVelocityField:
        del integrator, state
        raise KeyboardInterrupt

    monkeypatch.setattr(evaluator._CountingIntegrator, "step", interrupt_step)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(KeyboardInterrupt):
            evaluate_checkpointed_adjoint(context, request)

    failure = G2OperationalAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert failure.phase == "forward_step_write"
    assert failure.message == "KeyboardInterrupt"
    assert failure.progress.forward_step == 0
    assert failure.progress.segment_left is None
    assert failure.operation_trace.forward_steps == 0
    assert failure.operation_trace.events[0] == "call_consumed"
    assert not (scratch / "adjoint-result.json").exists()


def test_initial_manifest_fault_records_manifest_validation_phase(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "initial-manifest-fault"
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="initial_manifest_state",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )

    def fail_manifest_file(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise ValueError("injected initial manifest fault")

    monkeypatch.setattr(evaluator, "_require_manifest_file", fail_manifest_file)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="injected initial manifest fault"):
            evaluate_checkpointed_adjoint(context, request)

    failure = G2DeterministicAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert failure.phase == "manifest_endpoint_validation"
    assert failure.progress.forward_step == config.step_count
    assert failure.progress.segment_left is None
    assert failure.progress.segment_right is None
    assert failure.progress.reverse_step is None
    assert failure.operation_trace.reverse_steps == 0


def test_post_segment_inventory_fault_clears_completed_reversal_coordinate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    scratch = tmp_path / "post-segment-inventory-fault"
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="post_segment_state",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )
    original_inventory = evaluator._require_checkpoint_inventory
    inventory_calls = 0

    def fail_post_segment_inventory(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
    ) -> None:
        nonlocal inventory_calls
        inventory_calls += 1
        if inventory_calls == 2:
            raise ValueError("injected post-segment inventory fault")
        original_inventory(adapter, schedule)

    monkeypatch.setattr(evaluator, "_require_checkpoint_inventory", fail_post_segment_inventory)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="injected post-segment inventory fault"):
            evaluate_checkpointed_adjoint(context, request)

    failure = G2DeterministicAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert inventory_calls == 2
    assert failure.phase == "manifest_endpoint_validation"
    assert failure.progress.forward_step == config.step_count
    assert failure.progress.segment_left == 0
    assert failure.progress.segment_right == config.step_count
    assert failure.progress.reverse_step is None
    assert failure.operation_trace.reverse_steps == config.step_count


def test_local_packet2_oracle_rejects_changed_recomputed_endpoint() -> None:
    config = sealed_gate8b.frozen_g2_adjoint_config().integrations[1]
    initial = _dense_field(config)
    states = tuple(initial for _ in range(config.step_count + 1))

    with pytest.raises(AssertionError, match="recomputed a changed accepted endpoint"):
        _local_packet2_reverse(
            config,
            states,
            np.zeros_like(initial),
        )


@pytest.mark.parametrize("stride", (1, 9, 80))
def test_checkpointed_adjoint_matches_packet2_order_full_history_byte_for_byte(
    tmp_path: Path,
    gate8b_parity_oracle: _Gate8BParityOracle,
    stride: int,
) -> None:
    (
        integration,
        initial,
        _,
        _,
        expected_terminal,
        expected_terminal_covector,
        expected_initial_covector,
        expected_reverse,
        _,
        _,
    ) = gate8b_parity_oracle
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(integration),
        optimized_initial_field_id="gate8b_nonlinear_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=stride,
        ),
        scratch_directory=tmp_path / f"gate8b-stride-{stride}",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    assert result.terminal_state.to_bytes() == expected_terminal.tobytes(order="C")
    assert result.terminal_covector.to_bytes() == expected_terminal_covector.tobytes(order="C")
    assert result.initial_covector.to_bytes() == expected_initial_covector.tobytes(order="C")
    assert (
        tuple(
            (
                item.step_index,
                item.recomputed_terminal_sha256,
                item.incoming_covector_sha256,
                item.initial_covector_sha256,
            )
            for item in result.reverse_steps
        )
        == expected_reverse
    )
    assert result.operation_trace.regenerated_steps == integration.step_count
    assert result.operation_trace.reverse_steps == integration.step_count
    assert result.storage.maximum_live_accepted_states <= stride + 1


def test_packet2_projection_order_retains_bounded_legacy_roundoff_diagnostic(
    gate8b_parity_oracle: _Gate8BParityOracle,
) -> None:
    (
        integration,
        _,
        _,
        _,
        _,
        terminal_covector,
        packet2_initial_covector,
        _,
        legacy_initial_covector,
        reprojected_terminal_covector,
    ) = gate8b_parity_oracle
    terminal_words = np.frombuffer(terminal_covector.tobytes(order="C"), dtype=np.uint64)
    projected_words = np.frombuffer(
        reprojected_terminal_covector.tobytes(order="C"),
        dtype=np.uint64,
    )
    packet2_words = np.frombuffer(packet2_initial_covector.tobytes(order="C"), dtype=np.uint64)
    legacy_words = np.frombuffer(legacy_initial_covector.tobytes(order="C"), dtype=np.uint64)

    assert sha256(terminal_covector.tobytes(order="C")).hexdigest() == (
        "58b3bd2a68abb9a449f77aae34b6b41ee419f31bcef87d555c4596a1b60b1d3a"
    )
    assert sha256(reprojected_terminal_covector.tobytes(order="C")).hexdigest() == (
        "dc216c8d39bdf3a94040163507d7d0158e263fd620bbff34296b3a6a3df2e964"
    )
    assert sha256(packet2_initial_covector.tobytes(order="C")).hexdigest() == (
        "79c849da7925aff2783cf06ca72da0492c51baca7b742b5b6ed7bfe38fc43fd7"
    )
    assert sha256(legacy_initial_covector.tobytes(order="C")).hexdigest() == (
        "b1985bc97008c67117b6491814ed102354a8fd794080372135b572395b381c49"
    )
    assert np.count_nonzero(terminal_words != projected_words) == 4_634
    assert np.count_nonzero(packet2_words != legacy_words) == 55_284
    for left, right in (
        (terminal_covector, reprojected_terminal_covector),
        (packet2_initial_covector, legacy_initial_covector),
    ):
        relative = float(np.linalg.norm(left - right)) / max(
            float(np.linalg.norm(left)),
            float(np.linalg.norm(right)),
            1.0e-30,
        )
        assert relative <= 1.0e-14

    mutated_initial, _ = _local_packet2_reverse(
        integration,
        sealed_gate8b.integrate_forward_trajectory(
            integration,
            gate8b_parity_oracle[1],
            gate8b_parity_oracle[2],
        ).states,
        reprojected_terminal_covector,
    )
    assert mutated_initial.tobytes(order="C") != packet2_initial_covector.tobytes(order="C")
    assert mutated_initial.tobytes(order="C") == legacy_initial_covector.tobytes(order="C")


def test_checkpointed_adjoint_passes_formed_terminal_covector_directly_to_reversal(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    gate8b_parity_oracle: _Gate8BParityOracle,
) -> None:
    integration = gate8b_parity_oracle[0]
    initial = gate8b_parity_oracle[1]
    expected_terminal_covector = gate8b_parity_oracle[5]
    request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(integration),
        optimized_initial_field_id="packet2_order_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=80,
        ),
        scratch_directory=tmp_path / "packet2-direct-terminal-covector",
    )
    original_adjoint = evaluator._CountingIntegrator.step_with_adjoint
    calls = 0

    def observe_first_incoming(
        integrator: evaluator._CountingIntegrator,
        state: FourierVelocityField,
        incoming: FourierVelocityField,
    ) -> StateAdjointIntegrationStepFields:
        nonlocal calls
        if calls == 0:
            assert memoryview(incoming).cast("B") == memoryview(expected_terminal_covector).cast(
                "B"
            )
        calls += 1
        return original_adjoint(integrator, state, incoming)

    monkeypatch.setattr(
        evaluator._CountingIntegrator,
        "step_with_adjoint",
        observe_first_incoming,
    )
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, request)

    assert calls == integration.step_count


def test_n24_dense_storage_fixture_identities_are_independently_frozen() -> None:
    config = _integration_config(grid_size=24, step_count=16, time_step=0.0001)
    state = _n24_role_field(config, 2026090401)
    tangent = _n24_role_field(config, 2026090402)
    probe = _n24_role_field(config, 2026090403)
    expected = (
        "5c4c799a50c4387dda15809a7890bf48d917d72b0e5b45aa547785a678017c9a",
        "496ab13b4bacf74800bde1821d3e3d7aeda05eec066c7545045305366e0ae8f1",
        "55058b9c2ad7b96e36d395047aefca88593d6ccdfc6d8259858b463393ca1654",
    )

    assert (
        tuple(sha256(field.tobytes(order="C")).hexdigest() for field in (state, tangent, probe))
        == expected
    )
    assert all(field.nbytes == 663_552 for field in (state, tangent, probe))
    operators = SpectralOperators(config)
    assert np.linalg.norm(operators.nonlinear_hat(state)) == pytest.approx(
        5.604282491176143e-08,
        rel=1.0e-14,
    )
    assert np.linalg.norm(operators.linearized_nonlinear_hat(state, tangent)) == pytest.approx(
        7.835355157541095e-08,
        rel=1.0e-14,
    )
    assert np.linalg.norm(
        operators.adjoint_linearized_nonlinear_hat(state, probe)
    ) == pytest.approx(
        8.043796257702807e-08,
        rel=1.0e-14,
    )


@pytest.mark.parametrize(("step_count", "stride"), ((16, 4), (64, 8), (144, 12)))
def test_n24_checkpoint_storage_matches_exact_formulas(
    tmp_path: Path,
    step_count: int,
    stride: int,
) -> None:
    config = _integration_config(grid_size=24, step_count=step_count, time_step=0.0001)
    state = _n24_role_field(config, 2026090401)
    probe = _n24_role_field(config, 2026090403)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="storage_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="storage_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=stride,
        ),
        scratch_directory=tmp_path / f"n24-m{step_count}",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    checkpoint_count = int(np.ceil(step_count / stride)) + 1
    field_bytes = 3 * 24**3 * 16
    comparison_bytes = min(field_bytes // 2, 1_048_576)
    assert result.storage.checkpoint_file_count == checkpoint_count
    assert result.storage.checkpoint_disk_bytes == checkpoint_count * field_bytes
    assert result.storage.maximum_live_accepted_states == stride + 1
    assert result.storage.maximum_live_historical_bytes == (
        (stride + 1) * field_bytes + comparison_bytes
    )


def test_registry_managed_aliases_reject_hidden_alias_and_transfer_attacks(
    tmp_path: Path,
) -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    field = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
    stacked = np.zeros((2, *shape), dtype=np.dtype("<c16"), order="C")[0]
    noncontiguous = np.zeros((3, 6, 6, 12), dtype=np.dtype("<c16"))[:, :, :, ::2]
    wrong_endian = np.zeros(shape, dtype=np.dtype(">c16"), order="C")
    mapped = np.memmap(
        tmp_path / "mapped.c16",
        dtype=np.dtype("<c16"),
        mode="w+",
        shape=shape,
        order="C",
    )
    snapshot = freeze_optimizer_fourier_field(field)
    other_snapshot = freeze_optimizer_fourier_field(field)

    with G2OptimizerEvaluatorContext() as context:
        context.consume("state_only")
        with context.backing_registry(configuration) as registry:
            state_token = registry.register_array("accepted_state", field)
            for invalid in (stacked, noncontiguous, wrong_endian, mapped, field.view()):
                with pytest.raises(ValueError, match="exact owning one-field"):
                    registry.register_array("accepted_state", invalid)
            with pytest.raises(ValueError, match="relabeled"):
                registry.register_array("current_tangent", field)
            copied = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
            with registry.open_full_alias(
                state_token,
                "checkpoint_write_full",
                field,
            ) as full_alias:
                stale_token = full_alias.token
                stale_view = full_alias.view
                for invalid_alias in (
                    memoryview(copied).cast("B"),
                    memoryview(field).cast("B"),
                    full_alias.view[:-1],
                    full_alias.view[1:],
                    full_alias.view[::2],
                ):
                    with pytest.raises(ValueError, match="exact live registry-managed"):
                        full_alias.require_exact("checkpoint_write_full", invalid_alias)
                with pytest.raises(ValueError, match="exact live registry-managed"):
                    full_alias.require_exact("checkpoint_read_full", full_alias.view)
                with full_alias.slice(
                    "checkpoint_write_slice",
                    0,
                    field_bytes // 2,
                ) as current_slice:
                    with pytest.raises(ValueError, match="simultaneous current slices"):
                        full_alias.slice("checkpoint_write_slice", 1, field_bytes // 2)
                    _ = current_slice.view
            with pytest.raises(ValueError, match="stale or foreign"):
                registry.require_exact_alias(
                    stale_token,
                    "checkpoint_write_full",
                    stale_view,
                )
            with pytest.raises(ValueError, match="already closed"):
                full_alias.close()
            with pytest.raises(ValueError, match="stale or foreign"):
                registry.require_exact_alias(
                    evaluator._AliasToken(),
                    "checkpoint_write_full",
                    memoryview(field).cast("B"),
                )
            with pytest.raises(ValueError, match="wrong parent backing"):
                registry.open_full_alias(state_token, "checkpoint_read_full", field)
            comparison = evaluator._ComparisonBuffer(field_bytes // 2)
            comparison_token = registry.register_comparison(comparison)
            with pytest.raises(ValueError, match="observable private exporter"):
                registry.register_comparison(bytearray(field_bytes // 2))  # type: ignore[arg-type]
            with pytest.raises(ValueError, match="only one comparison"):
                registry.register_comparison(evaluator._ComparisonBuffer(field_bytes // 2))
            with pytest.raises(ValueError, match="frozen chunk"):
                registry.register_comparison(evaluator._ComparisonBuffer(field_bytes))
            checkpoint_path = "segment-checkpoints/state-00000000.c16"
            raw_token = registry.register_raw_checkpoint(checkpoint_path)
            writer_authority = evaluator._CheckpointWriteAuthority(
                registry,
                raw_token,
                state_token,
                checkpoint_path,
            )
            with writer_authority.open_alias(checkpoint_path, field):
                pass
            with pytest.raises(ValueError, match="already consumed"):
                writer_authority.open_alias(checkpoint_path, field)
            comparison_authority = evaluator._CheckpointCompareAuthority(
                registry,
                raw_token,
                state_token,
                comparison_token,
                checkpoint_path,
            )
            with comparison_authority.open_aliases(checkpoint_path) as aliases:
                assert evaluator._memoryview_owner(aliases.expected.view) is field
                assert evaluator._memoryview_owner(aliases.comparison.view) is comparison
            with pytest.raises(ValueError, match="already consumed"):
                comparison_authority.open_aliases(checkpoint_path)
            checkpoint = np.ones(shape, dtype=np.dtype("<c16"), order="C")
            checkpoint_token = registry.register_array("checkpoint_load", checkpoint)
            reader_authority = evaluator._CheckpointReadAuthority(
                registry,
                raw_token,
                checkpoint_token,
                checkpoint_path,
            )
            with reader_authority.open_alias(checkpoint_path, checkpoint):
                pass
            with pytest.raises(ValueError, match="already consumed"):
                reader_authority.open_alias(checkpoint_path, checkpoint)
            output_token = registry.register_output(
                "accepted_initial_state_output",
                snapshot,
            )
            with pytest.raises(ValueError, match="already registered"):
                registry.register_output("accepted_initial_state_output", other_snapshot)
            registry.release(raw_token)
            registry.release(comparison_token)
            registry.release(checkpoint_token)
            registry.release(state_token)
            with pytest.raises(ValueError, match="stale or foreign"):
                registry.release(state_token)
            registry.prepare_output_transfers(("accepted_initial_state_output",))
            with pytest.raises(ValueError, match="exact immutable snapshot"):
                registry.transfer_output(
                    output_token,
                    "accepted_initial_state_output",
                    other_snapshot,
                )
            registry.transfer_output(
                output_token,
                "accepted_initial_state_output",
                snapshot,
            )
            registry.require_transfers_complete_and_empty()

    mapped.flush()
    del mapped


def test_registry_managed_aliases_reject_live_cross_context_views_and_tokens() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    first_field = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
    second_field = np.ones(shape, dtype=np.dtype("<c16"), order="C")

    with G2OptimizerEvaluatorContext() as first_context:
        first_context.consume("state_only")
        with first_context.backing_registry(configuration) as first_registry:
            first_token = first_registry.register_array("accepted_state", first_field)
            with first_registry.open_full_alias(
                first_token,
                "checkpoint_write_full",
                first_field,
            ) as first_alias:
                with G2OptimizerEvaluatorContext() as second_context:
                    second_context.consume("state_only")
                    with second_context.backing_registry(configuration) as second_registry:
                        second_token = second_registry.register_array(
                            "accepted_state",
                            second_field,
                        )
                        with second_registry.open_full_alias(
                            second_token,
                            "checkpoint_write_full",
                            second_field,
                        ) as second_alias:
                            with pytest.raises(
                                ValueError,
                                match="exact live registry-managed",
                            ):
                                second_alias.require_exact(
                                    "checkpoint_write_full",
                                    first_alias.view,
                                )
                            with pytest.raises(ValueError, match="stale or foreign"):
                                second_registry.require_exact_alias(
                                    first_alias.token,
                                    "checkpoint_write_full",
                                    first_alias.view,
                                )
                        second_registry.release(second_token)
            first_registry.release(first_token)


@pytest.mark.parametrize("omitted_alias", ("full", "slice"))
def test_registry_managed_aliases_reject_omitted_release(
    omitted_alias: Literal["full", "slice"],
) -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    field = np.zeros(shape, dtype=np.dtype("<c16"), order="C")

    with G2OptimizerEvaluatorContext() as context:
        context.consume("state_only")
        with pytest.raises(RuntimeError, match="retained internal entries"):
            with context.backing_registry(configuration) as registry:
                token = registry.register_array("accepted_state", field)
                full_alias = registry.open_full_alias(
                    token,
                    "checkpoint_write_full",
                    field,
                )
                expected_alias_count = 1
                if omitted_alias == "slice":
                    full_alias.slice(
                        "checkpoint_write_slice",
                        0,
                        field_bytes // 2,
                    )
                    expected_alias_count = 2
                assert registry.alias_cardinality == expected_alias_count
                registry.release(token)


def test_role_history_rejects_released_owner_relabel_during_replacement() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    accepted = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
    checkpoint = np.ones(shape, dtype=np.dtype("<c16"), order="C")

    with G2OptimizerEvaluatorContext() as context:
        context.consume("state_only")
        with context.backing_registry(configuration) as registry:
            accepted_token = registry.register_array("accepted_state", accepted)
            checkpoint_token = registry.register_array("checkpoint_load", checkpoint)
            registry.release(checkpoint_token)

            with pytest.raises(ValueError, match="relabeled"):
                registry.replace_array(accepted_token, checkpoint)

            registry.release(accepted_token)


@pytest.mark.parametrize("retention", ("direct", "cache"))
def test_role_history_is_permanent_for_register_and_replace(
    retention: Literal["direct", "cache"],
) -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    roles: tuple[evaluator._ArrayRole, ...] = (
        "accepted_state",
        "current_tangent",
        "accepted_initial_replay",
        "checkpoint_load",
        "regenerated_state",
        "current_covector",
        "terminal_state_reload",
    )
    replaceable_roles: tuple[evaluator._ArrayRole, ...] = (
        "accepted_state",
        "current_tangent",
        "current_covector",
    )

    with G2OptimizerEvaluatorContext() as context:
        for old_role in roles:
            for new_role in roles:
                if new_role == old_role:
                    continue
                context.consume("state_only")
                old_owner = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
                cache = [old_owner] if retention == "cache" else []
                with context.backing_registry(configuration) as registry:
                    old_token = registry.register_array(old_role, old_owner)
                    registry.release(old_token)
                    candidate = cache[0] if cache else old_owner
                    records_before = tuple(registry._records.items())
                    aliases_before = tuple(registry._aliases.items())
                    seen_before = tuple(registry._seen_arrays)
                    observed_before = context.observed_array_references
                    counters_before = (
                        registry._maximum_live_accepted_states,
                        registry._maximum_live_comparison_buffers,
                        registry._maximum_live_comparison_bytes,
                        registry._maximum_live_historical_bytes,
                        registry._maximum_live_physical_bytes,
                        registry._maximum_raw_file_count,
                        registry._maximum_raw_disk_bytes,
                        registry._terminal_overlap_observations,
                    )
                    state_before = (
                        registry.cardinality,
                        registry.alias_cardinality,
                        registry._prepared_output_roles,
                    )
                    with pytest.raises(ValueError, match="relabeled"):
                        registry.register_array(new_role, candidate)
                    assert tuple(registry._records.items()) == records_before
                    assert tuple(registry._aliases.items()) == aliases_before
                    assert len(registry._seen_arrays) == len(seen_before)
                    assert all(
                        observed is expected
                        for observed, expected in zip(
                            registry._seen_arrays,
                            seen_before,
                            strict=True,
                        )
                    )
                    assert len(context.observed_array_references) == len(observed_before)
                    assert all(
                        observed is expected
                        for observed, expected in zip(
                            context.observed_array_references,
                            observed_before,
                            strict=True,
                        )
                    )
                    assert (
                        registry._maximum_live_accepted_states,
                        registry._maximum_live_comparison_buffers,
                        registry._maximum_live_comparison_bytes,
                        registry._maximum_live_historical_bytes,
                        registry._maximum_live_physical_bytes,
                        registry._maximum_raw_file_count,
                        registry._maximum_raw_disk_bytes,
                        registry._terminal_overlap_observations,
                    ) == counters_before
                    assert (
                        registry.cardinality,
                        registry.alias_cardinality,
                        registry._prepared_output_roles,
                    ) == state_before

            for replacement_role in replaceable_roles:
                if replacement_role == old_role:
                    continue
                context.consume("state_only")
                old_owner = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
                cache = [old_owner] if retention == "cache" else []
                current_owner = np.ones(shape, dtype=np.dtype("<c16"), order="C")
                with context.backing_registry(configuration) as registry:
                    old_token = registry.register_array(old_role, old_owner)
                    registry.release(old_token)
                    current_token = registry.register_array(replacement_role, current_owner)
                    before = registry._record(current_token)
                    before_content = (
                        before.role,
                        before.byte_length,
                        before.interval,
                        before.contributes_history,
                        before.content_sha256,
                        before.raw_path,
                    )
                    records_before = tuple(registry._records.items())
                    aliases_before = tuple(registry._aliases.items())
                    seen_before = tuple(registry._seen_arrays)
                    observed_before = context.observed_array_references
                    counters_before = (
                        registry._maximum_live_accepted_states,
                        registry._maximum_live_comparison_buffers,
                        registry._maximum_live_comparison_bytes,
                        registry._maximum_live_historical_bytes,
                        registry._maximum_live_physical_bytes,
                        registry._maximum_raw_file_count,
                        registry._maximum_raw_disk_bytes,
                        registry._terminal_overlap_observations,
                    )
                    state_before = (
                        registry.cardinality,
                        registry.alias_cardinality,
                        registry._prepared_output_roles,
                    )
                    candidate = cache[0] if cache else old_owner
                    with pytest.raises(ValueError, match="relabeled"):
                        registry.replace_array(current_token, candidate)
                    after = registry._record(current_token)
                    assert after is before
                    assert after.owner is current_owner
                    assert (
                        after.role,
                        after.byte_length,
                        after.interval,
                        after.contributes_history,
                        after.content_sha256,
                        after.raw_path,
                    ) == before_content
                    assert len(registry._records) == len(records_before)
                    assert all(
                        observed_token is expected_token and observed_record is expected_record
                        for (observed_token, observed_record), (
                            expected_token,
                            expected_record,
                        ) in zip(
                            registry._records.items(),
                            records_before,
                            strict=True,
                        )
                    )
                    assert tuple(registry._aliases.items()) == aliases_before
                    assert len(registry._seen_arrays) == len(seen_before)
                    assert all(
                        observed is expected
                        for observed, expected in zip(
                            registry._seen_arrays,
                            seen_before,
                            strict=True,
                        )
                    )
                    assert len(context.observed_array_references) == len(observed_before)
                    assert all(
                        observed is expected
                        for observed, expected in zip(
                            context.observed_array_references,
                            observed_before,
                            strict=True,
                        )
                    )
                    assert (
                        registry._maximum_live_accepted_states,
                        registry._maximum_live_comparison_buffers,
                        registry._maximum_live_comparison_bytes,
                        registry._maximum_live_historical_bytes,
                        registry._maximum_live_physical_bytes,
                        registry._maximum_raw_file_count,
                        registry._maximum_raw_disk_bytes,
                        registry._terminal_overlap_observations,
                    ) == counters_before
                    assert (
                        registry.cardinality,
                        registry.alias_cardinality,
                        registry._prepared_output_roles,
                    ) == state_before
                    registry.release(current_token)


def test_role_history_allows_same_role_replacement() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="state_only",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )

    with G2OptimizerEvaluatorContext() as context:
        for role in ("accepted_state", "current_tangent", "current_covector"):
            context.consume("state_only")
            prior_owner = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
            current_owner = np.ones(shape, dtype=np.dtype("<c16"), order="C")
            with context.backing_registry(configuration) as registry:
                prior_token = registry.register_array(role, prior_owner)
                registry.release(prior_token)
                current_token = registry.register_array(role, current_owner)
                registry.replace_array(current_token, prior_owner)
                assert registry._record(current_token).owner is prior_owner
                registry.release(current_token)


def test_registered_storage_evidence_rejects_coherent_high_water_mutation(
    tmp_path: Path,
) -> None:
    config = _integration_config(step_count=4)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="registered_storage_state",
        optimized_initial_field=freeze_optimizer_fourier_field(_dense_field(config)),
        terminal_probe_id="registered_storage_probe",
        terminal_probe_fixture_sha256=sha256(_dense_field(config, 12).tobytes()).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(_dense_field(config, 12)),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "registered-storage",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    mutated = result.storage.model_dump()
    mutated["maximum_live_accepted_states"] -= 1
    mutated["maximum_live_historical_bytes"] -= result.storage.field_bytes
    with pytest.raises(ValueError, match="source-derived"):
        type(result.accepted_envelope.payload).model_validate(
            {
                **result.accepted_envelope.payload.model_dump(),
                "storage": G2StorageEvidence.model_validate(mutated, strict=True),
            },
            strict=True,
        )


def test_physical_overlap_hook_observes_exact_live_terminal_records(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observations: list[tuple[str, str, int, int, bool, int]] = []

    def inspect_live_overlap(
        registry: evaluator._LiveBackingRegistry,
        reload_token: evaluator._BackingToken,
        output_token: evaluator._BackingToken,
    ) -> None:
        reload_record = registry._record(reload_token)
        output_record = registry._record(output_token)
        observations.append(
            (
                reload_record.role,
                output_record.role,
                reload_record.byte_length,
                output_record.byte_length,
                reload_record.owner is not output_record.owner,
                registry.alias_cardinality,
            )
        )

    monkeypatch.setattr(evaluator, "_terminal_physical_overlap_observer", inspect_live_overlap)
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="physical_overlap_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="physical_overlap_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "physical-overlap",
    )

    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, request)

    field_bytes = 3 * config.grid_size**3 * 16
    assert observations == [
        (
            "terminal_state_reload",
            "terminal_state_output",
            field_bytes,
            field_bytes,
            True,
            0,
        )
    ]


def test_physical_overlap_rejects_wrong_shared_aliased_and_double_observations() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="checkpointed_adjoint",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    terminal = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
    snapshot = freeze_optimizer_fourier_field(terminal)

    with G2OptimizerEvaluatorContext() as context:
        context.consume("checkpointed_adjoint")
        with context.backing_registry(configuration) as registry:
            reload_token = registry.register_array("terminal_state_reload", terminal)
            output_token = registry.register_output("terminal_state_output", snapshot)
            with pytest.raises(ValueError, match="exact live overlap"):
                registry.require_terminal_physical_overlap(output_token, reload_token)
            original_output = registry._record(output_token)
            registry._records[output_token] = original_output.model_copy(update={"owner": terminal})
            with pytest.raises(ValueError, match="exact live overlap"):
                registry.require_terminal_physical_overlap(reload_token, output_token)
            registry._records[output_token] = original_output
            original_reload = registry._record(reload_token)
            for reload_bytes, output_bytes in (
                (field_bytes // 2, field_bytes // 2),
                (field_bytes, 2 * field_bytes),
            ):
                registry._records[reload_token] = original_reload.model_copy(
                    update={"byte_length": reload_bytes}
                )
                registry._records[output_token] = original_output.model_copy(
                    update={"byte_length": output_bytes}
                )
                with pytest.raises(ValueError, match="exact live overlap"):
                    registry.require_terminal_physical_overlap(reload_token, output_token)
                assert registry._terminal_overlap_observations == 0
            registry._records[reload_token] = original_reload
            registry._records[output_token] = original_output
            registry._records[reload_token] = original_reload.model_copy(
                update={"raw_path": "segment-checkpoints/terminal.c16"}
            )
            with pytest.raises(ValueError, match="exact live overlap"):
                registry.require_terminal_physical_overlap(reload_token, output_token)
            assert registry._terminal_overlap_observations == 0
            registry._records[reload_token] = original_reload
            with registry.open_full_alias(
                reload_token,
                "checkpoint_read_full",
                terminal,
            ):
                with pytest.raises(ValueError, match="exact live overlap"):
                    registry.require_terminal_physical_overlap(reload_token, output_token)
            registry._maximum_live_physical_bytes = field_bytes
            registry.require_terminal_physical_overlap(reload_token, output_token)
            assert registry._maximum_live_physical_bytes == field_bytes
            with pytest.raises(ValueError, match="already observed"):
                registry.require_terminal_physical_overlap(reload_token, output_token)
            registry.release(reload_token)
            registry.prepare_output_transfers(("terminal_state_output",))
            registry.transfer_output(output_token, "terminal_state_output", snapshot)
            registry.require_transfers_complete_and_empty()


def test_physical_overlap_rejects_observation_after_reload_release() -> None:
    shape = (3, 6, 6, 6)
    field_bytes = 3 * 6**3 * 16
    configuration = evaluator._RegistryConfiguration(
        call_kind="checkpointed_adjoint",
        field_shape=shape,
        field_bytes=field_bytes,
        comparison_chunk_bytes=field_bytes // 2,
    )
    terminal = np.zeros(shape, dtype=np.dtype("<c16"), order="C")
    snapshot = freeze_optimizer_fourier_field(terminal)

    with G2OptimizerEvaluatorContext() as context:
        context.consume("checkpointed_adjoint")
        with pytest.raises(RuntimeError, match="exactly one terminal overlap"):
            with context.backing_registry(configuration) as registry:
                reload_token = registry.register_array("terminal_state_reload", terminal)
                output_token = registry.register_output("terminal_state_output", snapshot)
                registry.release(reload_token)
                with pytest.raises(ValueError, match="stale or foreign"):
                    registry.require_terminal_physical_overlap(reload_token, output_token)
                assert registry._terminal_overlap_observations == 0
                registry.prepare_output_transfers(("terminal_state_output",))
                registry.transfer_output(output_token, "terminal_state_output", snapshot)
                registry.require_transfers_complete_and_empty()


def test_missing_physical_overlap_observation_fails_checkpointed_adjoint(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def omit_overlap(
        registry: evaluator._LiveBackingRegistry,
        reload_token: evaluator._BackingToken,
        output_token: evaluator._BackingToken,
    ) -> None:
        del registry, reload_token, output_token

    monkeypatch.setattr(
        evaluator._LiveBackingRegistry,
        "require_terminal_physical_overlap",
        omit_overlap,
    )
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="missing_overlap_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="missing_overlap_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "missing-overlap",
    )

    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(RuntimeError, match="exactly one terminal overlap"):
            evaluate_checkpointed_adjoint(context, request)


def test_raw_checkpoint_barrier_observes_exact_regular_file_graph(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=4)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="raw_barrier_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="raw_barrier_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "raw-barrier",
    )
    observed = []

    def inspect_raw_files(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
        registry: evaluator._LiveBackingRegistry,
    ) -> None:
        del adapter, schedule, registry
        root_fd = os.open(
            request.scratch_directory,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        checkpoint_fd = os.open(
            "segment-checkpoints",
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=root_fd,
        )
        try:
            names = tuple(
                sorted(name for name in os.listdir(checkpoint_fd) if name.endswith(".c16"))
            )
            expected_indices = (0, 2, 4)
            assert names == tuple(f"state-{index:08d}.c16" for index in expected_indices)
            sizes = []
            for name in names:
                file_stat = os.stat(name, dir_fd=checkpoint_fd, follow_symlinks=False)
                assert stat.S_ISREG(file_stat.st_mode)
                sizes.append(file_stat.st_size)
            assert sizes == [3 * 6**3 * 16] * 3
            observed.append((len(names), sum(sizes)))
        finally:
            os.close(checkpoint_fd)
            os.close(root_fd)

    monkeypatch.setattr(evaluator, "_checkpoint_registry_barrier", inspect_raw_files)
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, request)

    assert observed == [(3, 3 * 3 * 6**3 * 16)]


def test_registry_observed_arrays_release_after_success_and_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    initial_descriptor_count = len(os.listdir("/proc/self/fd"))
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="lifetime_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="lifetime_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "lifetime-success",
    )
    with G2OptimizerEvaluatorContext() as success_context:
        result = evaluate_checkpointed_adjoint(success_context, request)
        success_references = success_context.observed_array_references
    del result
    gc.collect()
    assert success_references
    assert all(reference() is None for reference in success_references)

    def interrupt_at_barrier(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
        registry: evaluator._LiveBackingRegistry,
    ) -> None:
        del adapter, schedule, registry
        raise KeyboardInterrupt

    monkeypatch.setattr(evaluator, "_checkpoint_registry_barrier", interrupt_at_barrier)
    failed_request = request.model_copy(update={"scratch_directory": tmp_path / "lifetime-failure"})
    with G2OptimizerEvaluatorContext() as failure_context:
        with pytest.raises(KeyboardInterrupt) as exception_info:
            evaluate_checkpointed_adjoint(failure_context, failed_request)
        failure_references = failure_context.observed_array_references
    del exception_info
    gc.collect()
    assert failure_references
    assert all(reference() is None for reference in failure_references)
    assert len(os.listdir("/proc/self/fd")) == initial_descriptor_count


def test_registry_managed_aliases_cover_every_actual_checkpoint_view(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observations: list[tuple[str, str, int, int, bool]] = []
    original_observer = evaluator._registered_alias_pair_observer

    def inspect_alias_pair(
        full: evaluator._AliasLease,
        current: evaluator._AliasLease,
    ) -> None:
        original_observer(full, current)
        full_record = full._registry._alias_record(full.token)
        current_record = current._registry._alias_record(current.token)
        observations.append(
            (
                full_record.role,
                current_record.role,
                full_record.byte_length,
                current_record.byte_length,
                current_record.full_alias_token is full.token,
            )
        )

    monkeypatch.setattr(evaluator, "_registered_alias_pair_observer", inspect_alias_pair)
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="managed_alias_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="managed_alias_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "managed-aliases",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)
        io_references = context._observed_io_references

    observed_roles = {(full_role, slice_role) for full_role, slice_role, *_ in observations}
    assert observed_roles == {
        ("checkpoint_write_full", "checkpoint_write_slice"),
        ("checkpoint_read_full", "checkpoint_read_slice"),
        ("checkpoint_compare_buffer_full", "checkpoint_compare_buffer_slice"),
        ("checkpoint_compare_expected_full", "checkpoint_compare_expected_slice"),
    }
    assert observations
    assert all(full_bytes > 0 for _, _, full_bytes, _, _ in observations)
    assert all(0 < slice_bytes <= full_bytes for _, _, full_bytes, slice_bytes, _ in observations)
    assert all(is_bound for *_, is_bound in observations)
    del result
    gc.collect()
    assert io_references
    assert all(reference() is None for reference in io_references)


@pytest.mark.parametrize(
    "failing_role",
    (
        "checkpoint_write_slice",
        "checkpoint_read_slice",
        "checkpoint_compare_buffer_slice",
    ),
)
def test_registry_managed_aliases_release_after_actual_io_oserror(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failing_role: evaluator._AliasRole,
) -> None:
    initial_descriptor_count = len(os.listdir("/proc/self/fd"))
    original_observer = evaluator._registered_alias_pair_observer
    original_write = os.write
    original_readv = os.readv
    armed_operation: Literal["write", "readv"] | None = None

    def arm_failing_io(
        full: evaluator._AliasLease,
        current: evaluator._AliasLease,
    ) -> None:
        nonlocal armed_operation
        original_observer(full, current)
        current_record = current._registry._alias_record(current.token)
        if current_record.role == failing_role and armed_operation is None:
            armed_operation = "write" if failing_role == "checkpoint_write_slice" else "readv"

    def fail_armed_write(
        file_descriptor: evaluator._FileDescriptor,
        content: memoryview,
    ) -> G2BufferSliceByteLength:
        nonlocal armed_operation
        if armed_operation == "write":
            armed_operation = None
            raise OSError("injected registered checkpoint write failure")
        return original_write(file_descriptor, content)

    def fail_armed_readv(
        file_descriptor: evaluator._FileDescriptor,
        buffers: list[memoryview],
    ) -> G2BufferSliceByteLength:
        nonlocal armed_operation
        if armed_operation == "readv":
            armed_operation = None
            raise OSError("injected registered checkpoint read failure")
        return original_readv(file_descriptor, buffers)

    monkeypatch.setattr(evaluator, "_registered_alias_pair_observer", arm_failing_io)
    monkeypatch.setattr(os, "write", fail_armed_write)
    monkeypatch.setattr(os, "readv", fail_armed_readv)
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="alias_oserror_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="alias_oserror_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / f"alias-oserror-{failing_role}",
    )

    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="injected registered checkpoint") as exception_info:
            evaluate_checkpointed_adjoint(context, request)
        io_references = context._observed_io_references
        array_references = context.observed_array_references
    del exception_info
    gc.collect()
    assert armed_operation is None
    assert io_references
    assert all(reference() is None for reference in io_references)
    assert all(reference() is None for reference in array_references)
    assert len(os.listdir("/proc/self/fd")) == initial_descriptor_count


@pytest.mark.parametrize("retained_view_kind", ("derived", "sibling"))
def test_retained_alias_derived_or_sibling_comparison_view_keeps_exporter_live(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    retained_view_kind: Literal["derived", "sibling"],
) -> None:
    retained: list[memoryview] = []
    exporter_id: int | None = None
    original_observer = evaluator._registered_alias_pair_observer

    def retain_unregistered_comparison_view(
        full: evaluator._AliasLease,
        current: evaluator._AliasLease,
    ) -> None:
        nonlocal exporter_id
        original_observer(full, current)
        current_record = current._registry._alias_record(current.token)
        if current_record.role != "checkpoint_compare_buffer_slice" or retained:
            return
        exporter = current_record.ultimate_owner
        if type(exporter) is not evaluator._ComparisonBuffer:
            raise AssertionError("comparison alias has the wrong private exporter")
        retained.append(
            current.view[1:] if retained_view_kind == "derived" else memoryview(exporter).cast("B")
        )
        exporter_id = id(exporter)

    monkeypatch.setattr(
        evaluator,
        "_registered_alias_pair_observer",
        retain_unregistered_comparison_view,
    )
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="derived_comparison_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="derived_comparison_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / f"derived-comparison-{retained_view_kind}",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)
        io_references = context._observed_io_references
    del result
    gc.collect()
    assert retained
    assert exporter_id is not None
    assert any(
        reference() is not None and id(reference()) == exporter_id for reference in io_references
    )
    retained.clear()
    gc.collect()
    assert all(reference() is None for reference in io_references)


@pytest.mark.parametrize(
    ("retained_full_role", "retain_kind"),
    (
        ("checkpoint_write_full", "full"),
        ("checkpoint_write_full", "slice"),
        ("checkpoint_read_full", "full"),
        ("checkpoint_read_full", "slice"),
        ("checkpoint_compare_expected_full", "full"),
        ("checkpoint_compare_expected_full", "slice"),
        ("checkpoint_compare_buffer_full", "full"),
        ("checkpoint_compare_buffer_full", "slice"),
    ),
)
def test_retained_alias_keeps_registered_owner_observable_until_release(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    retained_full_role: evaluator._AliasRole,
    retain_kind: Literal["full", "slice"],
) -> None:
    retained: list[memoryview] = []
    retained_owner_id: int | None = None
    original_observer = evaluator._registered_alias_pair_observer

    def retain_comparison_slice(
        full: evaluator._AliasLease,
        current: evaluator._AliasLease,
    ) -> None:
        nonlocal retained_owner_id
        original_observer(full, current)
        full_record = full._registry._alias_record(full.token)
        current_record = current._registry._alias_record(current.token)
        if full_record.role == retained_full_role and not retained:
            retained.append(full.view if retain_kind == "full" else current.view)
            retained_owner_id = id(current_record.ultimate_owner)

    monkeypatch.setattr(evaluator, "_registered_alias_pair_observer", retain_comparison_slice)
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="retained_alias_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="retained_alias_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "retained-alias",
    )

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)
        io_references = context._observed_io_references
        owner_references = context.observed_array_references
    del result
    gc.collect()
    assert retained
    assert retained_owner_id is not None
    assert any(reference() is retained[0] for reference in io_references)
    assert any(
        reference() is not None and id(reference()) == retained_owner_id
        for reference in io_references
    ) or any(
        reference() is not None and id(reference()) == retained_owner_id
        for reference in owner_references
    )

    retained.clear()
    gc.collect()
    assert all(reference() is None for reference in io_references)
    assert all(reference() is None for reference in owner_references)


@pytest.mark.parametrize(
    ("retained_alias_role", "interrupt_occurrence"),
    (
        ("checkpoint_write_slice", 1),
        ("checkpoint_write_slice", 2),
        ("checkpoint_write_slice", 3),
        ("checkpoint_read_slice", 1),
        ("checkpoint_read_slice", 2),
        ("checkpoint_read_slice", 4),
        ("checkpoint_compare_expected_slice", 1),
        ("checkpoint_compare_expected_slice", 2),
        ("checkpoint_compare_expected_slice", 4),
        ("checkpoint_compare_buffer_slice", 1),
        ("checkpoint_compare_buffer_slice", 3),
        ("checkpoint_compare_buffer_slice", 8),
    ),
)
def test_retained_aliases_release_after_base_exception(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    retained_alias_role: evaluator._AliasRole,
    interrupt_occurrence: int,
) -> None:
    original_observer = evaluator._registered_alias_pair_observer
    original_write = os.write
    original_readv = os.readv
    config = _integration_config(step_count=2)
    field_bytes = 3 * config.grid_size**3 * 16
    short_write_bytes = field_bytes // 3
    short_read_bytes = field_bytes // 4
    occurrence = 0

    def short_write(
        file_descriptor: evaluator._FileDescriptor,
        content: memoryview,
    ) -> G2BufferSliceByteLength:
        return original_write(file_descriptor, content[:short_write_bytes])

    def short_readv(
        file_descriptor: evaluator._FileDescriptor,
        buffers: list[memoryview],
    ) -> G2BufferSliceByteLength:
        return original_readv(file_descriptor, [buffers[0][:short_read_bytes]])

    def interrupt_at_alias(
        full: evaluator._AliasLease,
        current: evaluator._AliasLease,
    ) -> None:
        nonlocal occurrence
        original_observer(full, current)
        current_record = current._registry._alias_record(current.token)
        if current_record.role == retained_alias_role:
            occurrence += 1
            if occurrence == interrupt_occurrence:
                raise KeyboardInterrupt

    monkeypatch.setattr(evaluator, "_registered_alias_pair_observer", interrupt_at_alias)
    monkeypatch.setattr(os, "write", short_write)
    monkeypatch.setattr(os, "readv", short_readv)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="alias_interrupt_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="alias_interrupt_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=(
            tmp_path / f"alias-interrupt-{retained_alias_role}-{interrupt_occurrence}"
        ),
    )

    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(KeyboardInterrupt) as exception_info:
            evaluate_checkpointed_adjoint(context, request)
        io_references = context._observed_io_references
    del exception_info
    gc.collect()
    assert occurrence == interrupt_occurrence
    assert io_references
    assert all(reference() is None for reference in io_references)


def test_repeated_state_and_tangent_calls_retain_no_registry_arrays() -> None:
    config = _integration_config(step_count=2)
    initial = freeze_optimizer_fourier_field(_dense_field(config))
    state_request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="repeated_state",
        optimized_initial_field=initial,
    )
    tangent_request = G2StateTangentRequest(
        request_kind="state_tangent",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="repeated_state",
        tangent_field_id="repeated_tangent",
        optimized_initial_field=initial,
        initial_tangent=freeze_optimizer_fourier_field(_dense_field(config, 12)),
    )
    with G2OptimizerEvaluatorContext() as context:
        first_state = evaluate_state_only(context, state_request)
        second_state = evaluate_state_only(context, state_request)
        first_tangent = evaluate_state_tangent(context, tangent_request)
        second_tangent = evaluate_state_tangent(context, tangent_request)
        references = context.observed_array_references
    assert first_state.terminal_state.to_bytes() == second_state.terminal_state.to_bytes()
    assert first_tangent.terminal_tangent.to_bytes() == second_tangent.terminal_tangent.to_bytes()
    del first_state, second_state, first_tangent, second_tangent
    gc.collect()
    assert references
    assert all(reference() is None for reference in references)


def test_cleanup_failure_releases_registry_arrays_and_descriptors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    initial_descriptor_count = len(os.listdir("/proc/self/fd"))
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="cleanup_lifetime_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="cleanup_lifetime_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / "cleanup-lifetime",
    )
    original_unlink = evaluator._ScratchAdapter.unlink

    def fail_first_raw_cleanup(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
    ) -> None:
        if relative.endswith(".c16"):
            raise OSError("injected raw cleanup failure")
        original_unlink(adapter, relative)

    monkeypatch.setattr(evaluator._ScratchAdapter, "unlink", fail_first_raw_cleanup)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="injected raw cleanup failure") as exception_info:
            evaluate_checkpointed_adjoint(context, request)
        references = context.observed_array_references
    del exception_info
    gc.collect()
    assert references
    assert all(reference() is None for reference in references)
    assert len(os.listdir("/proc/self/fd")) == initial_descriptor_count


def test_public_registry_rejects_stacked_accepted_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=1)
    request = G2StateOnlyRequest(
        request_kind="state_only",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="stacked_attack",
        optimized_initial_field=freeze_optimizer_fourier_field(_dense_field(config)),
    )
    original = evaluator._canonical_field
    retained: list[FourierVelocityField] = []

    def return_stacked_view(field: FourierVelocityField) -> FourierVelocityField:
        canonical = original(field)
        owner = np.empty((2, *canonical.shape), dtype=np.dtype("<c16"), order="C")
        owner[0] = canonical
        retained.append(owner)
        return np.asarray(owner[0], dtype=np.complex128)

    monkeypatch.setattr(evaluator, "_canonical_field", return_stacked_view)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="exact owning one-field"):
            evaluate_state_only(context, request)
    assert len(retained) == 1


def test_raw_checkpoint_sibling_fails_before_reversal(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    scratch = tmp_path / "raw-sibling"
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="raw_sibling_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="raw_sibling_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )
    original_write = evaluator._ScratchAdapter.write_registered_checkpoint
    reverse_calls = 0

    def add_sibling_after_terminal_write(
        adapter: evaluator._ScratchAdapter,
        relative: str,
        field: FourierVelocityField,
        authority: evaluator._CheckpointWriteAuthority,
    ) -> None:
        original_write(adapter, relative, field, authority)
        if relative == "segment-checkpoints/state-00000002.c16":
            (scratch / "segment-checkpoints" / "undeclared.c16").write_bytes(
                field.tobytes(order="C")
            )

    def count_reverse(
        integrator: evaluator._CountingIntegrator,
        accepted: FourierVelocityField,
        incoming: FourierVelocityField,
    ) -> StateAdjointIntegrationStepFields:
        nonlocal reverse_calls
        reverse_calls += 1
        return FixedStepIntegratingFactorRK4.step_with_adjoint(
            integrator,
            accepted,
            incoming,
        )

    monkeypatch.setattr(
        evaluator._ScratchAdapter,
        "write_registered_checkpoint",
        add_sibling_after_terminal_write,
    )
    monkeypatch.setattr(evaluator._CountingIntegrator, "step_with_adjoint", count_reverse)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(ValueError, match="inventory differs"):
            evaluate_checkpointed_adjoint(context, request)
    assert reverse_calls == 0
    assert not (scratch / "adjoint-failure.json").exists()
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=scratch))
    assert isinstance(audit, G2ScratchAuditInvalid)


@pytest.mark.parametrize(
    ("allocation_role", "delta"),
    tuple(
        (role, delta)
        for role in (
            "accepted_state",
            "checkpoint_load",
            "regenerated_state",
            "comparison_chunk",
            "terminal_state_snapshot",
            "terminal_tangent_snapshot",
            "accepted_initial_replay",
            "initial_adjoint_covector_snapshot",
            "raw_checkpoint_file",
        )
        for delta in (-1, 1)
    ),
)
def test_every_allocation_count_mutation_is_rejected(
    tmp_path: Path,
    allocation_role: _AllocationField,
    delta: _MutationDelta,
) -> None:
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="allocation_count_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="allocation_count_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=tmp_path / f"allocation-{allocation_role}-{delta}",
    )
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, request)

    payload = result.accepted_envelope.payload.model_dump()
    allocations = payload["operation_trace"]["allocations"]
    allocations[allocation_role] += delta
    with pytest.raises(ValidationError):
        type(result.accepted_envelope.payload).model_validate(payload, strict=True)


def test_checkpoint_allocations_precede_fallible_io(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    scratch = tmp_path / "allocation-before-write"
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="allocation_before_write_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="allocation_before_write_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )

    def fail_first_checkpoint_write(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        field: FourierVelocityField,
        authority: evaluator._CheckpointWriteAuthority,
    ) -> None:
        del adapter, relative, field, authority
        raise OSError("injected checkpoint write failure")

    monkeypatch.setattr(
        evaluator._ScratchAdapter,
        "write_registered_checkpoint",
        fail_first_checkpoint_write,
    )
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="injected checkpoint write failure"):
            evaluate_checkpointed_adjoint(context, request)

    failure = G2OperationalAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert failure.operation_trace.allocations.accepted_state == 1
    assert failure.operation_trace.allocations.raw_checkpoint_file == 1
    assert failure.operation_trace.forward_steps == 0


def test_checkpoint_load_allocation_precedes_fallible_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _integration_config(step_count=2)
    state = _dense_field(config)
    probe = _dense_field(config, 12)
    scratch = tmp_path / "allocation-before-read"
    request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="allocation_before_read_state",
        optimized_initial_field=freeze_optimizer_fourier_field(state),
        terminal_probe_id="allocation_before_read_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=scratch,
    )

    def fail_first_checkpoint_read(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        target: FourierVelocityField,
        authority: evaluator._CheckpointReadAuthority,
    ) -> Sha256Digest:
        del adapter, relative, target, authority
        raise OSError("injected checkpoint read failure")

    monkeypatch.setattr(
        evaluator._ScratchAdapter,
        "read_registered_checkpoint",
        fail_first_checkpoint_read,
    )
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="injected checkpoint read failure"):
            evaluate_checkpointed_adjoint(context, request)

    failure = G2OperationalAdjointFailure.model_validate_json(
        (scratch / "adjoint-failure.json").read_bytes(),
        strict=True,
    )
    assert failure.operation_trace.allocations.checkpoint_load == 1
    assert failure.operation_trace.reverse_steps == 0


@pytest.mark.parametrize(
    "scenario",
    (
        _RssScenario(
            step_count=16,
            checkpoint_stride=4,
            variant="stacked",
            hidden_history_bytes=11_280_384,
            rss_threshold_kib=5_508,
        ),
        _RssScenario(
            step_count=64,
            checkpoint_stride=8,
            variant="bytes",
            hidden_history_bytes=43_130_880,
            rss_threshold_kib=21_060,
        ),
        _RssScenario(
            step_count=144,
            checkpoint_stride=12,
            variant="cache",
            hidden_history_bytes=96_215_040,
            rss_threshold_kib=46_980,
        ),
    ),
)
def test_fresh_process_rss_detects_every_unregistered_history_representation(
    tmp_path: Path,
    scenario: _RssScenario,
    rss_coordinator: _RssCoordinatorHarness,
) -> None:
    assert sys.platform == "linux"
    assert Path("/proc/self/status").is_file()
    assert isinstance(os.sysconf("SC_PAGE_SIZE"), int)
    baseline_response = rss_coordinator.request(
        _RssMeasurementCommand(
            job_identity=f"{scenario.variant}_baseline",
            step_count=scenario.step_count,
            checkpoint_stride=scenario.checkpoint_stride,
            variant="baseline",
            scratch_directory=tmp_path / "baseline",
        )
    )
    mutant_response = rss_coordinator.request(
        _RssMeasurementCommand(
            job_identity=f"{scenario.variant}_mutant",
            step_count=scenario.step_count,
            checkpoint_stride=scenario.checkpoint_stride,
            variant=scenario.variant,
            scratch_directory=tmp_path / "mutant",
        )
    )
    assert isinstance(baseline_response, _RssMeasurementSuccess)
    assert isinstance(mutant_response, _RssMeasurementSuccess)
    rss_coordinator.measurement_responses.extend((baseline_response, mutant_response))
    assert baseline_response.coordinator_pid == rss_coordinator.readiness.coordinator_pid
    assert mutant_response.coordinator_pid == rss_coordinator.readiness.coordinator_pid
    assert baseline_response.launcher_rss_kib == mutant_response.launcher_rss_kib
    baseline = baseline_response.worker
    mutant = mutant_response.worker
    assert baseline.worker_pid not in rss_coordinator.worker_pids
    rss_coordinator.worker_pids.add(baseline.worker_pid)
    assert mutant.worker_pid not in rss_coordinator.worker_pids
    rss_coordinator.worker_pids.add(mutant.worker_pid)
    assert baseline.worker_ppid == rss_coordinator.readiness.coordinator_pid
    assert mutant.worker_ppid == rss_coordinator.readiness.coordinator_pid
    assert baseline.worker_start_method == "spawn"
    assert mutant.worker_start_method == "spawn"
    assert baseline.variant == "baseline"
    assert baseline.hidden_history_bytes == 0
    assert baseline.hidden_history_sha256 is None
    assert mutant.variant == scenario.variant
    assert mutant.hidden_history_bytes == scenario.hidden_history_bytes
    assert mutant.hidden_history_sha256 is not None
    assert baseline.scientific == mutant.scientific
    observed_delta = mutant.peak_rss_kib - baseline.peak_rss_kib
    logger.info(
        "Packet2B RSS pair variant=%s baseline=%d KiB mutant=%d KiB delta=%d KiB required=%d KiB",
        scenario.variant,
        baseline.peak_rss_kib,
        mutant.peak_rss_kib,
        observed_delta,
        scenario.rss_threshold_kib,
    )
    assert observed_delta >= scenario.rss_threshold_kib


def test_rss_wire_discriminator_matrix_rejects_all_144_ordered_substitutions(
    tmp_path: Path,
) -> None:
    (
        coordinator_commands,
        worker_commands,
        coordinator_responses,
        worker_responses,
    ) = _rss_canonical_wire_instances(tmp_path)
    assert len(coordinator_commands) == 4
    assert len(worker_commands) == 2
    assert len(coordinator_responses) == 11
    assert len(worker_responses) == 5
    assert len(_RSS_COORDINATOR_COMMAND_ADAPTER.json_schema()["discriminator"]["mapping"]) == 4
    assert len(_RSS_WORKER_COMMAND_ADAPTER.json_schema()["discriminator"]["mapping"]) == 2
    assert len(_RSS_COORDINATOR_RESPONSE_ADAPTER.json_schema()["discriminator"]["mapping"]) == 11
    assert len(_RSS_WORKER_RESPONSE_ADAPTER.json_schema()["discriminator"]["mapping"]) == 5
    assert len({command.message_kind for command in coordinator_commands}) == 4
    assert len({command.message_kind for command in worker_commands}) == 2
    assert len({response.message_kind for response in coordinator_responses}) == 11
    assert len({response.message_kind for response in worker_responses}) == 5

    rejected_mutations = 0
    for coordinator_command in coordinator_commands:
        raw = _rss_wire_bytes(coordinator_command)
        assert (
            _accept_rss_coordinator_command(
                raw,
                coordinator_command.message_kind,
                _rss_command_lifecycle_state(coordinator_command),
            )
            == coordinator_command
        )
        for coordinator_alternate in coordinator_commands:
            if coordinator_alternate.message_kind == coordinator_command.message_kind:
                continue
            mutant = raw.replace(
                coordinator_command.message_kind.encode("ascii"),
                coordinator_alternate.message_kind.encode("ascii"),
                1,
            )
            with pytest.raises((ValueError, ValidationError)):
                _accept_rss_coordinator_command(
                    mutant,
                    coordinator_command.message_kind,
                    _rss_command_lifecycle_state(coordinator_command),
                )
            rejected_mutations += 1

    for worker_command in worker_commands:
        raw = _rss_wire_bytes(worker_command)
        assert _accept_rss_worker_command(raw, worker_command.message_kind) == worker_command
        for worker_alternate in worker_commands:
            if worker_alternate.message_kind == worker_command.message_kind:
                continue
            mutant = raw.replace(
                worker_command.message_kind.encode("ascii"),
                worker_alternate.message_kind.encode("ascii"),
                1,
            )
            with pytest.raises((ValueError, ValidationError)):
                _accept_rss_worker_command(mutant, worker_command.message_kind)
            rejected_mutations += 1

    for coordinator_response in coordinator_responses:
        raw = _rss_wire_bytes(coordinator_response)
        response_command = _rss_response_command(coordinator_response, coordinator_commands)
        assert (
            _accept_rss_coordinator_response(
                raw,
                coordinator_response.message_kind,
                response_command,
                501,
                401,
            )
            == coordinator_response
        )
        for response_alternate in coordinator_responses:
            if response_alternate.message_kind == coordinator_response.message_kind:
                continue
            mutant = raw.replace(
                coordinator_response.message_kind.encode("ascii"),
                response_alternate.message_kind.encode("ascii"),
                1,
            )
            with pytest.raises((ValueError, ValidationError)):
                _accept_rss_coordinator_response(
                    mutant,
                    coordinator_response.message_kind,
                    response_command,
                    501,
                    401,
                )
            rejected_mutations += 1

    for worker_response in worker_responses:
        raw = _rss_wire_bytes(worker_response)
        worker_response_command = _rss_worker_response_command(worker_response, worker_commands)
        assert (
            _accept_rss_worker_response(
                raw,
                worker_response.message_kind,
                worker_response_command,
                601,
                501,
            )
            == worker_response
        )
        for worker_response_alternate in worker_responses:
            if worker_response_alternate.message_kind == worker_response.message_kind:
                continue
            mutant = raw.replace(
                worker_response.message_kind.encode("ascii"),
                worker_response_alternate.message_kind.encode("ascii"),
                1,
            )
            with pytest.raises((ValueError, ValidationError)):
                _accept_rss_worker_response(
                    mutant,
                    worker_response.message_kind,
                    worker_response_command,
                    601,
                    501,
                )
            rejected_mutations += 1

    assert rejected_mutations == 12 + 2 + 110 + 20 == 144


def test_checkpointed_calibration_adjoint_satisfies_independent_pairing(
    tmp_path: Path,
    gate8b_parity_oracle: _Gate8BParityOracle,
) -> None:
    integration, initial, direction, probe, *_ = gate8b_parity_oracle
    trajectory = _trajectory_context(integration)
    tangent_request = G2StateTangentRequest(
        request_kind="state_tangent",
        trajectory_context=trajectory,
        optimized_initial_field_id="gate8b_initial",
        tangent_field_id="gate8b_direction",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        initial_tangent=freeze_optimizer_fourier_field(direction),
    )
    adjoint_request = G2CalibrationAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="calibration_probe",
        trajectory_context=trajectory,
        optimized_initial_field_id="gate8b_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        terminal_probe_id="connected_rank_three_probe",
        terminal_probe_fixture_sha256=sha256(probe.tobytes(order="C")).hexdigest(),
        terminal_probe=freeze_optimizer_fourier_field(probe),
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=9,
        ),
        scratch_directory=tmp_path / "pairing-adjoint",
    )

    with G2OptimizerEvaluatorContext() as context:
        tangent = evaluate_state_tangent(context, tangent_request)
        adjoint = evaluate_checkpointed_adjoint(context, adjoint_request)

    operators = SpectralOperators(integration)
    left = operators.energy_inner_product(probe, tangent.terminal_tangent.as_array())
    right = operators.energy_inner_product(adjoint.initial_covector.as_array(), direction)
    scale = max(
        abs(left),
        abs(right),
        np.sqrt(operators.energy_inner_product(probe, probe))
        * np.sqrt(
            operators.energy_inner_product(
                tangent.terminal_tangent.as_array(),
                tangent.terminal_tangent.as_array(),
            )
        ),
        np.sqrt(
            operators.energy_inner_product(
                adjoint.initial_covector.as_array(),
                adjoint.initial_covector.as_array(),
            )
        )
        * np.sqrt(operators.energy_inner_product(direction, direction)),
        1.0e-30,
    )
    assert abs(left - right) / scale <= 1.0e-11
    assert min(abs(left), abs(right)) / scale >= 1.0e-10


def test_checkpointed_objective_gradient_matches_centered_manifold_difference(
    tmp_path: Path,
    gate8b_parity_oracle: _Gate8BParityOracle,
) -> None:
    integration, initial, direction, *_ = gate8b_parity_oracle
    trajectory = _trajectory_context(integration)
    adjoint_request = G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=trajectory,
        optimized_initial_field_id="gate8b_initial",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2CalibrationCheckpointPolicy(
            policy_kind="explicit_calibration",
            checkpoint_stride=9,
        ),
        scratch_directory=tmp_path / "finite-difference-adjoint",
    )
    operators = SpectralOperators(integration)
    raw_tangent = sealed_gate8b.retraction_derivative(operators, initial, direction)
    normalized_direction = sealed_gate8b.normalize_tangent_enstrophy(operators, raw_tangent)

    with G2OptimizerEvaluatorContext() as context:
        adjoint = evaluate_checkpointed_adjoint(context, adjoint_request)
        endpoint_objectives: dict[float, tuple[float, float]] = {}
        finite_differences: dict[float, float] = {}
        for epsilon in (1.0e-3, 3.0e-4, 1.0e-4, 3.0e-5, 1.0e-5):
            signed_objectives: list[float] = []
            for sign in (-1.0, 1.0):
                retracted = retract_to_enstrophy(
                    operators,
                    G2RetractionRequest(
                        request_kind="fixed_enstrophy_retraction",
                        base_field_id="gate8b_initial",
                        displacement_field_id="finite_difference_displacement",
                        base_field=freeze_optimizer_fourier_field(initial),
                        displacement=freeze_optimizer_fourier_field(
                            sign * epsilon * normalized_direction
                        ),
                        target_enstrophy=100.0,
                        structure_tolerance=1.0e-12,
                    ),
                )
                state_request = G2StateOnlyRequest(
                    request_kind="state_only",
                    trajectory_context=trajectory,
                    optimized_initial_field_id="finite_difference_endpoint",
                    optimized_initial_field=retracted.field,
                )
                signed_objectives.append(
                    evaluate_state_only(context, state_request).objective.terminal_enstrophy
                )
            endpoint_objectives[epsilon] = (signed_objectives[0], signed_objectives[1])
            finite_differences[epsilon] = (signed_objectives[1] - signed_objectives[0]) / (
                2.0 * epsilon
            )

    adjoint_derivative = operators.energy_inner_product(
        adjoint.initial_covector.as_array(),
        normalized_direction,
    )
    errors = {
        epsilon: abs(finite_difference - adjoint_derivative)
        / max(abs(finite_difference), abs(adjoint_derivative), 1.0e-30)
        for epsilon, finite_difference in finite_differences.items()
    }
    assert errors[1.0e-4] <= 1.0e-6
    assert min(errors[3.0e-5], errors[1.0e-5]) <= 1.0e-5
    assert len(endpoint_objectives) == 5
    assert abs(adjoint_derivative) / max(adjoint.objective.terminal_enstrophy, 1.0e-30) >= 1.0e-10


# PACKET2C_REPAIR2_OWNED_REGION_START
type _P2COracleDescriptorRole = Literal[
    "oracle_ancestor",
    "oracle_component",
    "oracle_root",
    "oracle_directory",
    "oracle_entry",
    "oracle_file",
]
type _P2CDescriptorSemanticRole = evaluator._DescriptorRole | _P2COracleDescriptorRole
type _P2CDescriptorObservation = tuple[int, _P2CDescriptorSemanticRole, int, int]


class _P2CRetainedArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    spelling: str
    artifact_kind: Literal["directory", "file"]
    device: int
    inode: int
    byte_length: int | None
    exact_bytes: bytes | None
    sha256: str | None


class _P2CRetainedAnchor:
    def __init__(self, root: Path) -> None:
        if not root.is_absolute() or root.name in {"", ".", ".."}:
            raise ValueError("retained oracle root must be canonical and absolute")
        self._leaf = root.name
        self._owned: list[int] = []
        self._closed: list[int] = []
        current = self._adopt(
            os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC),
            "oracle_ancestor",
        )
        for component in root.parts[1:-1]:
            current = self._adopt(
                os.open(
                    component,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=current,
                ),
                "oracle_component",
            )
        self._parent_fd = current

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, exc, traceback
        self.close()

    def _adopt(self, file_fd: int, role: _P2COracleDescriptorRole) -> int:
        del role
        self._owned.append(file_fd)
        return file_fd

    def _close(self, file_fd: int) -> None:
        self._owned.remove(file_fd)
        os.close(file_fd)
        self._closed.append(file_fd)

    def close(self) -> None:
        for file_fd in reversed(tuple(self._owned)):
            self._close(file_fd)
        for file_fd in self._closed:
            with pytest.raises(OSError) as error_info:
                os.fstat(file_fd)
            assert error_info.value.errno == errno.EBADF

    def snapshot(self) -> tuple[_P2CRetainedArtifact, ...]:
        try:
            root_fd = self._adopt(
                os.open(
                    self._leaf,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=self._parent_fd,
                ),
                "oracle_root",
            )
        except FileNotFoundError:
            return ()
        observed: list[_P2CRetainedArtifact] = []
        try:
            self._walk(root_fd, "", observed)
        finally:
            self._close(root_fd)
        return tuple(sorted(observed, key=lambda artifact: artifact.spelling))

    def root_exists(self) -> bool:
        try:
            root_fd = os.open(
                self._leaf,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                dir_fd=self._parent_fd,
            )
        except FileNotFoundError:
            return False
        adopted = self._adopt(root_fd, "oracle_root")
        self._close(adopted)
        return True

    def read_artifact(self, relative: str) -> bytes:
        components = relative.split("/")
        if not components or any(component in {"", ".", ".."} for component in components):
            raise ValueError("retained oracle artifact path is not normalized")
        root_fd = self._adopt(
            os.open(
                self._leaf,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                dir_fd=self._parent_fd,
            ),
            "oracle_root",
        )
        parent_fd = root_fd
        descendants: list[int] = []
        try:
            for component in components[:-1]:
                parent_fd = self._adopt(
                    os.open(
                        component,
                        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                        dir_fd=parent_fd,
                    ),
                    "oracle_directory",
                )
                descendants.append(parent_fd)
            file_fd = self._adopt(
                os.open(
                    components[-1],
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=parent_fd,
                ),
                "oracle_file",
            )
            try:
                identity = os.fstat(file_fd)
                if not stat.S_ISREG(identity.st_mode) or identity.st_size > 4_194_304:
                    raise ValueError("retained oracle artifact is not a bounded regular file")
                chunks: list[bytes] = []
                remaining = identity.st_size
                while remaining:
                    chunk = os.read(file_fd, min(remaining, 65_536))
                    if not chunk:
                        raise ValueError("retained oracle artifact is truncated")
                    chunks.append(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise ValueError("retained oracle artifact changed while reading")
                return b"".join(chunks)
            finally:
                self._close(file_fd)
        finally:
            for descendant_fd in reversed(descendants):
                self._close(descendant_fd)
            self._close(root_fd)

    def _walk(
        self,
        directory_fd: int,
        prefix: str,
        observed: list[_P2CRetainedArtifact],
    ) -> None:
        with os.scandir(directory_fd) as entries:
            names = tuple(sorted(entry.name for entry in entries))
        for name in names:
            spelling = name if not prefix else f"{prefix}/{name}"
            file_fd = self._adopt(
                os.open(
                    name,
                    os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=directory_fd,
                ),
                "oracle_entry",
            )
            try:
                identity = os.fstat(file_fd)
                if stat.S_ISDIR(identity.st_mode):
                    observed.append(
                        _P2CRetainedArtifact(
                            spelling=f"{spelling}/",
                            artifact_kind="directory",
                            device=identity.st_dev,
                            inode=identity.st_ino,
                            byte_length=None,
                            exact_bytes=None,
                            sha256=None,
                        )
                    )
                    self._walk(file_fd, spelling, observed)
                    continue
                if not stat.S_ISREG(identity.st_mode):
                    raise ValueError("retained oracle found a nonregular artifact")
                digest = sha256()
                chunks: list[bytes] = []
                remaining = identity.st_size
                while remaining:
                    chunk = os.read(file_fd, min(remaining, 65_536))
                    if not chunk:
                        raise ValueError("retained oracle found a truncated artifact")
                    digest.update(chunk)
                    if not spelling.endswith(".c16"):
                        chunks.append(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise ValueError("retained oracle artifact changed while reading")
                observed.append(
                    _P2CRetainedArtifact(
                        spelling=spelling,
                        artifact_kind="file",
                        device=identity.st_dev,
                        inode=identity.st_ino,
                        byte_length=identity.st_size,
                        exact_bytes=None if spelling.endswith(".c16") else b"".join(chunks),
                        sha256=digest.hexdigest(),
                    )
                )
            finally:
                self._close(file_fd)


def _packet2c_observe_now(root: Path) -> tuple[_P2CRetainedArtifact, ...]:
    with _P2CRetainedAnchor(root) as anchor:
        return anchor.snapshot()


def _packet2c_root_exists(root: Path) -> bool:
    with _P2CRetainedAnchor(root) as anchor:
        return anchor.root_exists()


def _packet2c_read_now(root: Path, relative: str) -> bytes:
    with _P2CRetainedAnchor(root) as anchor:
        return anchor.read_artifact(relative)


def _packet2c_live_fd_set() -> frozenset[int]:
    candidates = {int(name) for name in os.listdir("/proc/self/fd") if name.isdigit()}
    live: set[int] = set()
    for file_fd in candidates:
        try:
            os.fstat(file_fd)
        except OSError:
            continue
        live.add(file_fd)
    return frozenset(live)


class _P2CDescriptorHarnessEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    captured: list[_P2CDescriptorObservation] = Field(default_factory=list)


@pytest.fixture(autouse=True)
def _packet2c_shared_descriptor_harness(
    request: pytest.FixtureRequest,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[_P2CDescriptorHarnessEvidence]:
    evidence = _P2CDescriptorHarnessEvidence()
    if not request.node.name.startswith("test_packet2c"):
        yield evidence
        return
    gc.collect()
    baseline = _packet2c_live_fd_set()
    fixture_fd = os.open(
        tmp_path,
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
    )
    witness_name = f"foreign-witness-{os.getpid()}-{id(request)}.bin"
    created_fd = os.open(
        witness_name,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC,
        0o600,
        dir_fd=fixture_fd,
    )
    witness_bytes = b"Packet2C shared foreign descriptor witness"
    assert os.write(created_fd, witness_bytes) == len(witness_bytes)
    os.close(created_fd)
    witness_fd = os.open(
        witness_name,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
        dir_fd=fixture_fd,
    )
    witness_stat = os.fstat(witness_fd)
    captured = evidence.captured
    original_adopt = evaluator._DescriptorRegistry.adopt
    original_oracle_adopt = _P2CRetainedAnchor._adopt

    def observe_adoption(
        registry: evaluator._DescriptorRegistry,
        role: evaluator._DescriptorRole,
        file_fd: evaluator._FileDescriptor,
    ) -> evaluator._FileDescriptor:
        adopted = original_adopt(registry, role, file_fd)
        identity = os.fstat(adopted)
        captured.append((adopted, role, identity.st_dev, identity.st_ino))
        return adopted

    def observe_oracle_adoption(
        anchor: _P2CRetainedAnchor,
        file_fd: int,
        role: _P2COracleDescriptorRole,
    ) -> int:
        adopted = original_oracle_adopt(anchor, file_fd, role)
        identity = os.fstat(adopted)
        captured.append((adopted, role, identity.st_dev, identity.st_ino))
        return adopted

    monkeypatch.setattr(evaluator._DescriptorRegistry, "adopt", observe_adoption)
    monkeypatch.setattr(_P2CRetainedAnchor, "_adopt", observe_oracle_adoption)
    try:
        yield evidence
    finally:
        gc.collect()
        expected_live = baseline | {fixture_fd, witness_fd}
        assert _packet2c_live_fd_set() == expected_live
        observed_witness = os.fstat(witness_fd)
        assert (observed_witness.st_dev, observed_witness.st_ino) == (
            witness_stat.st_dev,
            witness_stat.st_ino,
        )
        assert os.pread(witness_fd, len(witness_bytes), 0) == witness_bytes
        for file_fd, _, _, _ in captured:
            with pytest.raises(OSError) as error_info:
                os.fstat(file_fd)
            assert error_info.value.errno == errno.EBADF
        os.close(witness_fd)
        os.unlink(witness_name, dir_fd=fixture_fd)
        os.close(fixture_fd)
        gc.collect()
        assert _packet2c_live_fd_set() == baseline


type _P2CFailureRecordPreparationStage = Literal[
    "forensics_snapshot",
    "failure_model_construction",
    "canonical_serialization",
    "strict_writer_preflight",
]
type _P2CAliasReleasePoint = Literal[
    "release_barrier_before",
    "registry_release",
    "release_barrier_after",
]
type _P2CFaultPosition = Literal["before", "after"]
type _P2CFailureKind = Literal["oserror", "keyboard_interrupt", "process_exit"]
type _P2CWriterRole = Literal["raw", "manifest", "precleanup", "accepted", "failure_record"]
type _P2CWriterSubstage = Literal[
    "parent_open",
    "temporary_open",
    "write_first",
    "write_middle",
    "write_final",
    "stream_flush",
    "file_fsync",
    "replace",
    "parent_fsync",
    "file_close",
    "cleanup_unlink",
    "cleanup_fsync",
]
type _P2CLifecycleInstance = Literal[
    "segment_mkdir",
    "segment_root_fsync",
    "segment_open_identity",
    "checkpoint_unlink_first",
    "checkpoint_unlink_interior",
    "checkpoint_unlink_last",
    "checkpoint_manifest_unlink",
    "segment_cleanup_fsync",
    "segment_rmdir",
    "segment_removal_root_fsync",
    "first_pathname_revalidation",
    "precleanup_unlink",
    "final_root_fsync",
    "final_inventory",
    "accepted_reread",
    "second_pathname_revalidation",
    "adapter_exit_first",
    "adapter_exit_middle",
    "adapter_exit_last",
    "capability_eligibility",
    "capability_registry_insertion",
    "result_handoff",
]
type _P2CQualificationStage = Literal[
    "requested_parent_fsync",
    "requested_root_mkdir",
    "requested_root_parent_fsync",
    "requested_root_open",
    "requested_root_identity",
    "qualification_mkdir",
    "qualification_root_fsync",
    "qualification_open",
    "qualification_identity",
    "qualification_temporary_open",
    "qualification_write",
    "qualification_flush",
    "qualification_file_fsync",
    "qualification_replace",
    "qualification_directory_fsync",
    "qualification_unlink",
    "qualification_rmdir",
    "qualification_final_root_fsync",
]
type _P2CRacePoint = Literal[
    "before_leaf_create",
    "before_first_checkpoint_write",
    "before_first_revalidation",
    "after_first_revalidation",
    "before_second_revalidation",
]
type _P2CRaceComponent = Literal["level_a", "level_b", "requested_parent", "scratch_leaf"]
type _P2CRaceAttack = Literal["directory_replacement", "symlink_substitution"]
type _P2CSegmentAdoptionStage = Literal[
    "segment_mkdir",
    "segment_root_fsync",
    "segment_open",
    "segment_identity",
]


class _P2CWriterCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    role: _P2CWriterRole
    substage: _P2CWriterSubstage
    position: _P2CFaultPosition
    failure_kind: _P2CFailureKind


class _P2CLifecycleCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    instance: _P2CLifecycleInstance
    position: _P2CFaultPosition
    failure_kind: _P2CFailureKind


class _P2CQualificationCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    stage: _P2CQualificationStage
    position: _P2CFaultPosition
    failure_kind: _P2CFailureKind


class _P2CRaceCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    point: _P2CRacePoint
    component: _P2CRaceComponent
    attack: _P2CRaceAttack


class _P2CSegmentAdoptionCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    stage: _P2CSegmentAdoptionStage
    position: _P2CFaultPosition
    failure_kind: _P2CFailureKind


type _P2CBoundedOperationPrefix = Annotated[
    tuple[str, ...],
    Field(min_length=1, max_length=64),
]
type _P2CBoundedIdentityPrefix = Annotated[
    tuple[tuple[str, int, int], ...],
    Field(min_length=1, max_length=16),
]
type _P2CChildProcessId = Annotated[int, Field(gt=0)]


class _P2CAbruptTokenBase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    consumed_public_call: Literal[True]
    operation_prefix: _P2CBoundedOperationPrefix
    child_pid: _P2CChildProcessId


class _P2CQualificationAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["qualification"]
    matrix_key: str
    stage: _P2CQualificationStage
    position: _P2CFaultPosition
    schedule_count: Literal[0]
    operator_count: Literal[0]
    integrator_count: Literal[0]
    registry_count: Literal[0]
    fft_count: Literal[0]
    numerical_field_count: Literal[0]
    receipt_count: Literal[0]
    reservation_count: Literal[0]
    result_count: Literal[0]
    capability_count: Literal[0]
    failure_record_count: Literal[0]
    exit_code: Literal[84]

    @model_validator(mode="after")
    def validate_exact_key_and_prefix(self) -> Self:
        expected = f"{self.stage}|{self.position}|process_exit"
        if self.matrix_key != expected:
            raise ValueError("qualification abrupt token matrix key differs from its fields")
        if self.operation_prefix != (f"{self.stage}:{self.position}",):
            raise ValueError("qualification abrupt token operation prefix is not exact")
        return self


class _P2CComponentInitialAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["component_initial"]
    component_identity: _P2CBoundedIdentityPrefix
    schedule_count: Literal[0]
    operator_count: Literal[0]
    integrator_count: Literal[0]
    receipt_state: Literal["absent"]
    exit_code: Literal[87]


class _P2CComponentFirstRevalidationAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["component_first_revalidation"]
    component_identity: _P2CBoundedIdentityPrefix
    forward_step_count: Annotated[int, Field(ge=1, le=4)]
    scientific_digest: str
    receipt_state: Literal["absent"]
    exit_code: Literal[88]


class _P2CComponentSecondRevalidationAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["component_second_revalidation"]
    component_identity: _P2CBoundedIdentityPrefix
    forward_step_count: Literal[4]
    scientific_digest: str
    receipt_state: Literal["one_pending"]
    reservation_created: Literal[False]
    result_created: Literal[False]
    commit_started: Literal[False]
    handoff_started: Literal[False]
    exit_code: Literal[89]


class _P2CSegmentAdoptionAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["segment_adoption"]
    matrix_key: str
    stage: _P2CSegmentAdoptionStage
    position: _P2CFaultPosition
    namespace_prefix: Annotated[tuple[str, ...], Field(max_length=1)]
    numerical_progress: Literal["none"]
    receipt_state: Literal["absent"]
    exit_code: Literal[86]

    @model_validator(mode="after")
    def validate_exact_key_and_prefix(self) -> Self:
        expected = f"{self.stage}|{self.position}|process_exit"
        if self.matrix_key != expected:
            raise ValueError("segment-adoption abrupt token matrix key differs from its fields")
        expected_namespace = (
            ("segment-checkpoints/",)
            if self.stage != "segment_mkdir" or self.position == "after"
            else ()
        )
        if self.namespace_prefix != expected_namespace:
            raise ValueError("segment-adoption abrupt token namespace prefix is not exact")
        if self.operation_prefix != (f"{self.stage}:{self.position}",):
            raise ValueError("segment-adoption abrupt token operation prefix is not exact")
        return self


class _P2CWriterAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["writer"]
    matrix_key: str
    role: _P2CWriterRole
    writer_coordinates: ArtifactPath
    substage: _P2CWriterSubstage
    position: _P2CFaultPosition
    publication_prefix: Annotated[tuple[str, ...], Field(max_length=8)]
    scientific_progress: Literal[
        "forward_checkpoint",
        "checkpoint_complete",
        "adjoint_complete",
        "failure_record",
    ]
    receipt_state: Literal["absent", "one_pending"]
    exit_code: Literal[83]

    @model_validator(mode="after")
    def validate_exact_key_and_prefix(self) -> Self:
        expected = f"{self.role}|{self.substage}|{self.position}|process_exit"
        if self.matrix_key != expected:
            raise ValueError("writer abrupt token matrix key differs from its fields")
        if self.writer_coordinates != _packet2c_role_path(self.role):
            raise ValueError("writer abrupt token coordinates differ from its role")
        if self.operation_prefix != (f"{self.role}:{self.substage}:{self.position}",):
            raise ValueError("writer abrupt token operation prefix is not exact")
        return self


class _P2CLifecycleAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["lifecycle"]
    matrix_key: str
    broad_phase: Literal["initial_validation", "cleanup"]
    instance: _P2CLifecycleInstance
    lifecycle_coordinates: str
    position: _P2CFaultPosition
    scientific_progress: Literal["pre_numerical", "adjoint_complete"]
    filesystem_prefix: Annotated[tuple[str, ...], Field(max_length=8)]
    receipt_state: Literal["absent", "one_pending", "revoked"]
    exit_code: Literal[85]

    @model_validator(mode="after")
    def validate_exact_key_and_prefix(self) -> Self:
        expected = f"{self.instance}|{self.position}|process_exit"
        if self.matrix_key != expected:
            raise ValueError("lifecycle abrupt token matrix key differs from its fields")
        expected_phase = (
            "initial_validation"
            if self.instance in {"segment_mkdir", "segment_root_fsync", "segment_open_identity"}
            else "cleanup"
        )
        if self.broad_phase != expected_phase:
            raise ValueError("lifecycle abrupt token broad phase differs from its point")
        if self.lifecycle_coordinates != _packet2c_lifecycle_stage(self.instance):
            raise ValueError("lifecycle abrupt token coordinates differ from its point")
        if self.operation_prefix != (f"{self.instance}:{self.position}",):
            raise ValueError("lifecycle abrupt token operation prefix is not exact")
        return self


class _P2CCleanupAbruptToken(_P2CAbruptTokenBase):
    token_kind: Literal["cleanup"]
    cleanup_target: str
    prerequisite_primary_key: str
    cleanup_coordinates: str
    position: _P2CFaultPosition
    deletion_prefix: Annotated[tuple[str, ...], Field(max_length=8)]
    secondary_failure_count: Annotated[int, Field(ge=0, le=8)]
    receipt_state: Literal["absent", "revoked"]
    exit_code: Literal[94]


type _P2CAbruptToken = Annotated[
    _P2CQualificationAbruptToken
    | _P2CComponentInitialAbruptToken
    | _P2CComponentFirstRevalidationAbruptToken
    | _P2CComponentSecondRevalidationAbruptToken
    | _P2CSegmentAdoptionAbruptToken
    | _P2CWriterAbruptToken
    | _P2CLifecycleAbruptToken
    | _P2CCleanupAbruptToken,
    Field(discriminator="token_kind"),
]
_P2C_ABRUPT_TOKEN_ADAPTER: TypeAdapter[_P2CAbruptToken] = TypeAdapter(_P2CAbruptToken)


type _P2CAbruptTokenKind = Literal[
    "qualification",
    "component_initial",
    "component_first_revalidation",
    "component_second_revalidation",
    "segment_adoption",
    "writer",
    "lifecycle",
    "cleanup",
]


def _packet2c_abrupt_wire(token: _P2CAbruptToken) -> bytes:
    encoded = token.model_dump_json().encode("utf-8")
    assert 0 < len(encoded) <= 16_384
    return encoded


def _packet2c_receive_abrupt_token(
    connection: Connection,
    expected_kind: _P2CAbruptTokenKind,
    child_pid: int,
) -> _P2CAbruptToken:
    raw = connection.recv()
    assert isinstance(raw, bytes)
    assert 0 < len(raw) <= 16_384
    token = _P2C_ABRUPT_TOKEN_ADAPTER.validate_json(raw, strict=True)
    assert token.token_kind == expected_kind
    assert token.consumed_public_call is True
    assert token.child_pid == child_pid
    return token


def _packet2c_assert_child_descriptor_namespace_reaped(child_pid: int) -> None:
    assert not os.access(f"/proc/{child_pid}/fd", os.F_OK)


_P2C_WRITER_ROLES: tuple[_P2CWriterRole, ...] = (
    "raw",
    "manifest",
    "precleanup",
    "accepted",
    "failure_record",
)
_P2C_WRITER_SUBSTAGES: tuple[_P2CWriterSubstage, ...] = (
    "parent_open",
    "temporary_open",
    "write_first",
    "write_middle",
    "write_final",
    "stream_flush",
    "file_fsync",
    "replace",
    "parent_fsync",
    "file_close",
    "cleanup_unlink",
    "cleanup_fsync",
)
_P2C_FAULT_POSITIONS: tuple[_P2CFaultPosition, ...] = ("before", "after")
_P2C_FAILURE_KINDS: tuple[_P2CFailureKind, ...] = (
    "oserror",
    "keyboard_interrupt",
    "process_exit",
)
_P2C_QUALIFICATION_STAGES: tuple[_P2CQualificationStage, ...] = (
    "requested_parent_fsync",
    "requested_root_mkdir",
    "requested_root_parent_fsync",
    "requested_root_open",
    "requested_root_identity",
    "qualification_mkdir",
    "qualification_root_fsync",
    "qualification_open",
    "qualification_identity",
    "qualification_temporary_open",
    "qualification_write",
    "qualification_flush",
    "qualification_file_fsync",
    "qualification_replace",
    "qualification_directory_fsync",
    "qualification_unlink",
    "qualification_rmdir",
    "qualification_final_root_fsync",
)
_P2C_QUALIFICATION_CASES: tuple[_P2CQualificationCase, ...] = tuple(
    _P2CQualificationCase(stage=stage, position=position, failure_kind=failure_kind)
    for stage in _P2C_QUALIFICATION_STAGES
    for position in _P2C_FAULT_POSITIONS
    for failure_kind in _P2C_FAILURE_KINDS
)
_P2C_RACE_POINTS: tuple[_P2CRacePoint, ...] = (
    "before_leaf_create",
    "before_first_checkpoint_write",
    "before_first_revalidation",
    "after_first_revalidation",
    "before_second_revalidation",
)
_P2C_RACE_COMPONENTS: tuple[_P2CRaceComponent, ...] = (
    "level_a",
    "level_b",
    "requested_parent",
    "scratch_leaf",
)
_P2C_RACE_ATTACKS: tuple[_P2CRaceAttack, ...] = (
    "directory_replacement",
    "symlink_substitution",
)
_P2C_RACE_CASES: tuple[_P2CRaceCase, ...] = tuple(
    _P2CRaceCase(point=point, component=component, attack=attack)
    for point in _P2C_RACE_POINTS
    for component in _P2C_RACE_COMPONENTS
    if point != "before_leaf_create" or component != "scratch_leaf"
    for attack in _P2C_RACE_ATTACKS
)
_P2C_SEGMENT_ADOPTION_STAGES: tuple[_P2CSegmentAdoptionStage, ...] = (
    "segment_mkdir",
    "segment_root_fsync",
    "segment_open",
    "segment_identity",
)
_P2C_SEGMENT_ADOPTION_CASES: tuple[_P2CSegmentAdoptionCase, ...] = tuple(
    _P2CSegmentAdoptionCase(stage=stage, position=position, failure_kind=failure_kind)
    for stage in _P2C_SEGMENT_ADOPTION_STAGES
    for position in _P2C_FAULT_POSITIONS
    for failure_kind in _P2C_FAILURE_KINDS
)
_P2C_WRITER_CASES: tuple[_P2CWriterCase, ...] = tuple(
    _P2CWriterCase(
        role=role,
        substage=substage,
        position=position,
        failure_kind=failure_kind,
    )
    for role in _P2C_WRITER_ROLES
    for substage in _P2C_WRITER_SUBSTAGES
    for position in _P2C_FAULT_POSITIONS
    for failure_kind in _P2C_FAILURE_KINDS
)
_P2C_LIFECYCLE_INSTANCES: tuple[_P2CLifecycleInstance, ...] = (
    "segment_mkdir",
    "segment_root_fsync",
    "segment_open_identity",
    "checkpoint_unlink_first",
    "checkpoint_unlink_interior",
    "checkpoint_unlink_last",
    "checkpoint_manifest_unlink",
    "segment_cleanup_fsync",
    "segment_rmdir",
    "segment_removal_root_fsync",
    "first_pathname_revalidation",
    "precleanup_unlink",
    "final_root_fsync",
    "final_inventory",
    "accepted_reread",
    "second_pathname_revalidation",
    "adapter_exit_first",
    "adapter_exit_middle",
    "adapter_exit_last",
    "capability_eligibility",
    "capability_registry_insertion",
    "result_handoff",
)
_P2C_LIFECYCLE_CASES: tuple[_P2CLifecycleCase, ...] = tuple(
    _P2CLifecycleCase(
        instance=instance,
        position=position,
        failure_kind=failure_kind,
    )
    for instance in _P2C_LIFECYCLE_INSTANCES
    for position in _P2C_FAULT_POSITIONS
    for failure_kind in _P2C_FAILURE_KINDS
)


def test_placeholder_path_is_not_used(tmp_path: Path) -> None:
    assert not _packet2c_root_exists(tmp_path / "segment-checkpoints")


def _packet2c_role_path(role: _P2CWriterRole) -> ArtifactPath:
    if role == "raw":
        return "segment-checkpoints/state-00000000.c16"
    if role == "manifest":
        return "segment-checkpoints/checkpoint-manifest.json"
    if role == "precleanup":
        return "adjoint-precleanup.json"
    if role == "accepted":
        return "adjoint-result.json"
    return "adjoint-failure.json"


def _packet2c_writer_attempt(
    root: Path,
    case: _P2CWriterCase,
    notify_hook: Callable[[bytes], None] | None = None,
) -> None:
    reached = False
    cleanup_triggered = False
    context = G2OptimizerEvaluatorContext()

    def inject(
        role: evaluator._WriterRole,
        substage: evaluator._WriterSubstage,
        position: evaluator._FaultPosition,
        file_fd: evaluator._FileDescriptor | None,
    ) -> None:
        nonlocal cleanup_triggered, reached
        if (
            case.substage in ("cleanup_unlink", "cleanup_fsync")
            and not cleanup_triggered
            and role == case.role
            and substage == "file_fsync"
            and position == "after"
        ):
            cleanup_triggered = True
            raise OSError("packet2c cleanup prerequisite")
        if reached or (role, substage, position) != (case.role, case.substage, case.position):
            return
        reached = True
        if notify_hook is not None:
            scientific_progress_by_role: dict[
                _P2CWriterRole,
                Literal[
                    "forward_checkpoint",
                    "checkpoint_complete",
                    "adjoint_complete",
                    "failure_record",
                ],
            ] = {
                "raw": "forward_checkpoint",
                "manifest": "checkpoint_complete",
                "precleanup": "adjoint_complete",
                "accepted": "adjoint_complete",
                "failure_record": "failure_record",
            }
            scientific_progress: Literal[
                "forward_checkpoint",
                "checkpoint_complete",
                "adjoint_complete",
                "failure_record",
            ] = scientific_progress_by_role[case.role]
            notify_hook(
                _packet2c_abrupt_wire(
                    _P2CWriterAbruptToken(
                        token_kind="writer",
                        matrix_key=(f"{case.role}|{case.substage}|{case.position}|process_exit"),
                        role=case.role,
                        writer_coordinates=_packet2c_role_path(case.role),
                        substage=case.substage,
                        position=case.position,
                        consumed_public_call=True,
                        publication_prefix=_packet2c_writer_expected_inventory(case, abrupt=True),
                        scientific_progress=scientific_progress,
                        receipt_state=(
                            "one_pending" if context._pending_receipt is not None else "absent"
                        ),
                        operation_prefix=(f"{role}:{substage}:{position}",),
                        child_pid=os.getpid(),
                        exit_code=83,
                    )
                )
            )
        if position == "after" and substage == "file_close":
            assert file_fd is not None
            with pytest.raises(OSError):
                os.fstat(file_fd)
        if case.failure_kind == "process_exit":
            os._exit(83)
        if case.failure_kind == "keyboard_interrupt":
            raise KeyboardInterrupt("Packet2C writer interruption")
        raise OSError("Packet2C writer fault")

    def inject_primary(
        point: G2FailurePoint,
        position: evaluator._FaultPosition,
        real_operation: str,
    ) -> None:
        del real_operation
        if (
            case.role == "failure_record"
            and point.point_kind == "computation"
            and point.substage == "accepted_state_structure"
            and position == "before"
        ):
            raise ValueError("Packet2C failure-record primary")

    original = evaluator._atomic_writer_barrier
    original_point = evaluator._failure_point_barrier
    evaluator._atomic_writer_barrier = inject
    evaluator._failure_point_barrier = inject_primary
    try:
        with context:
            try:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
            finally:
                assert context.ledger().checkpointed_adjoint_call == 1
                assert context._pending_capability is None
                assert context._pending_receipt is None
    finally:
        evaluator._atomic_writer_barrier = original
        evaluator._failure_point_barrier = original_point
    if not reached:
        raise AssertionError("Packet2C writer fault hook was not reached")


def _packet2c_writer_exit_child(
    case_json: str,
    root_text: str,
    connection: Connection,
) -> None:
    case = _P2CWriterCase.model_validate_json(case_json, strict=True)
    root = TypeAdapter(G2OptimizerScratchDirectory).validate_python(root_text, strict=True)
    try:
        _packet2c_writer_attempt(root, case, connection.send)
    finally:
        connection.close()


def _packet2c_inventory(root: Path) -> tuple[str, ...]:
    return tuple(artifact.spelling for artifact in _packet2c_observe_now(root))


_P2C_WRITER_PAYLOAD: bytes = b"packet2c-writer-payload"


def _packet2c_writer_expected_inventory(
    case: _P2CWriterCase,
    abrupt: bool,
) -> tuple[str, ...]:
    destination = _packet2c_role_path(case.role)
    destination_path = PurePosixPath(destination)
    temporary_ordinal = {
        "raw": 1,
        "manifest": 4,
        "precleanup": 5,
        "accepted": 6,
        "failure_record": 1,
    }[case.role]
    temporary = str(
        destination_path.parent / f".{destination_path.name}.tmp-{temporary_ordinal:08d}"
    ).removeprefix("./")
    raw_paths = tuple(f"segment-checkpoints/state-{step:08d}.c16" for step in (0, 2, 4))
    if case.role == "raw":
        base: tuple[str, ...] = ("segment-checkpoints/",)
    elif case.role == "manifest":
        base = ("segment-checkpoints/", *raw_paths)
    elif case.role == "precleanup":
        base = (
            "segment-checkpoints/",
            "segment-checkpoints/checkpoint-manifest.json",
            *raw_paths,
        )
    elif case.role == "accepted":
        base = ("adjoint-precleanup.json",)
    else:
        base = ()
    failure: tuple[str, ...] = (
        () if abrupt or case.role == "failure_record" else ("adjoint-failure.json",)
    )
    if not abrupt:
        if case.substage == "cleanup_unlink" and case.position == "before":
            return tuple(sorted((*base, temporary)))
        if case.substage in ("cleanup_unlink", "cleanup_fsync"):
            return tuple(sorted((*base, *failure)))
        completed_replace = _P2C_WRITER_SUBSTAGES.index(
            case.substage
        ) > _P2C_WRITER_SUBSTAGES.index("replace") or (
            case.substage == "replace" and case.position == "after"
        )
        completed: tuple[str, ...] = (destination,) if completed_replace else ()
        if case.role == "failure_record":
            return tuple(sorted((*base, *completed)))
        return tuple(sorted((*base, *completed, *failure)))
    if case.substage == "parent_open" or (
        case.substage == "temporary_open" and case.position == "before"
    ):
        return tuple(sorted(base))
    if case.substage == "cleanup_unlink":
        return (
            tuple(sorted((*base, temporary))) if case.position == "before" else tuple(sorted(base))
        )
    if case.substage == "cleanup_fsync":
        return tuple(sorted(base))
    completed_replace = _P2C_WRITER_SUBSTAGES.index(case.substage) > _P2C_WRITER_SUBSTAGES.index(
        "replace"
    ) or (case.substage == "replace" and case.position == "after")
    return tuple(sorted((*base, destination if completed_replace else temporary)))


def _packet2c_expected_temporary_length(case: _P2CWriterCase, abrupt: bool) -> int:
    if not abrupt:
        return len(_P2C_WRITER_PAYLOAD)
    first = len(_P2C_WRITER_PAYLOAD) // 3
    middle = (2 * len(_P2C_WRITER_PAYLOAD)) // 3
    if case.substage == "temporary_open":
        return 0
    if case.substage == "write_first":
        return 0 if case.position == "before" else first
    if case.substage == "write_middle":
        return first if case.position == "before" else middle
    if case.substage == "write_final":
        return middle if case.position == "before" else len(_P2C_WRITER_PAYLOAD)
    return len(_P2C_WRITER_PAYLOAD)


def _assert_packet2c_writer_namespace(root: Path, case: _P2CWriterCase, abrupt: bool) -> None:
    expected = _packet2c_writer_expected_inventory(case, abrupt)
    assert _packet2c_inventory(root) == expected
    destination_relative = _packet2c_role_path(case.role)
    temporary_ordinal = {
        "raw": 1,
        "manifest": 4,
        "precleanup": 5,
        "accepted": 6,
        "failure_record": 1,
    }[case.role]
    destination_path = PurePosixPath(destination_relative)
    temporary_relative = str(
        destination_path.parent / f".{destination_path.name}.tmp-{temporary_ordinal:08d}"
    ).removeprefix("./")
    inventory = _packet2c_inventory(root)
    if destination_relative in inventory:
        content = _packet2c_read_now(root, destination_relative)
        if case.role == "raw":
            assert len(content) == 10_368
            assert sha256(content).hexdigest() == (
                "6598a05221e1a8226541711a068ca75a89b3ba9836eab05a2807a864be1e05e6"
            )
        elif case.role == "manifest":
            G2CheckpointManifest.model_validate_json(content, strict=True)
        elif case.role == "precleanup":
            G2PrecleanupAdjointRecord.model_validate_json(content, strict=True)
        elif case.role == "accepted":
            G2AcceptedAdjointEnvelope.model_validate_json(content, strict=True)
        else:
            TypeAdapter(G2AdjointFailure).validate_json(content, strict=True)
    if temporary_relative in inventory:
        temporary_bytes = _packet2c_read_now(root, temporary_relative)
        if case.role == "raw":
            full_length = 10_368
            expected_length = {
                "temporary_open": 0,
                "write_first": 0 if case.position == "before" else full_length // 3,
                "write_middle": (
                    full_length // 3 if case.position == "before" else (2 * full_length) // 3
                ),
                "write_final": (
                    (2 * full_length) // 3 if case.position == "before" else full_length
                ),
            }.get(case.substage, full_length)
            assert len(temporary_bytes) == expected_length
        else:
            assert case.substage != "temporary_open" or len(temporary_bytes) == 0


def test_packet2c_frozen_fault_matrix_counts() -> None:
    accepted_writer_cases = tuple(case for case in _P2C_WRITER_CASES if case.role == "accepted")
    assert len(_P2C_WRITER_ROLES) == 5
    assert len(_P2C_WRITER_SUBSTAGES) == 12
    assert len(_P2C_WRITER_CASES) == 360
    assert len(_P2C_QUALIFICATION_STAGES) == 18
    assert len(_P2C_QUALIFICATION_CASES) == 108
    assert len(_P2C_RACE_CASES) == 38
    assert len(_P2C_SEGMENT_ADOPTION_CASES) == 24
    assert len(_P2C_LIFECYCLE_INSTANCES) == 22
    assert len(_P2C_LIFECYCLE_CASES) == 132
    assert len(accepted_writer_cases) == 72
    assert len(_P2C_LIFECYCLE_CASES) + len(accepted_writer_cases) == 204


def _packet2c_key_digest(keys: tuple[str, ...]) -> str:
    assert len(keys) == len(set(keys))
    return sha256(("\n".join(sorted(keys)) + "\n").encode("ascii")).hexdigest()


def test_packet2c_repair_r11_exact_matrix_key_digests() -> None:
    roles = ("raw", "manifest", "precleanup", "accepted", "failure_record")
    writer_stages = (
        "parent_open",
        "temporary_open",
        "write_first",
        "write_middle",
        "write_final",
        "stream_flush",
        "file_fsync",
        "replace",
        "parent_fsync",
        "file_close",
        "cleanup_unlink",
        "cleanup_fsync",
    )
    positions = ("before", "after")
    failures = ("oserror", "keyboard_interrupt", "process_exit")
    writer = tuple(
        f"{role}|{stage}|{position}|{failure}"
        for role in roles
        for stage in writer_stages
        for position in positions
        for failure in failures
    )
    qualification_stages = (
        "requested_parent_fsync",
        "requested_root_mkdir",
        "requested_root_parent_fsync",
        "requested_root_open",
        "requested_root_identity",
        "qualification_mkdir",
        "qualification_root_fsync",
        "qualification_open",
        "qualification_identity",
        "qualification_temporary_open",
        "qualification_write",
        "qualification_flush",
        "qualification_file_fsync",
        "qualification_replace",
        "qualification_directory_fsync",
        "qualification_unlink",
        "qualification_rmdir",
        "qualification_final_root_fsync",
    )
    qualification = tuple(
        f"{stage}|{position}|{failure}"
        for stage in qualification_stages
        for position in positions
        for failure in failures
    )
    lifecycle_instances = (
        "segment_mkdir",
        "segment_root_fsync",
        "segment_open_identity",
        "checkpoint_unlink_first",
        "checkpoint_unlink_interior",
        "checkpoint_unlink_last",
        "checkpoint_manifest_unlink",
        "segment_cleanup_fsync",
        "segment_rmdir",
        "segment_removal_root_fsync",
        "first_pathname_revalidation",
        "precleanup_unlink",
        "final_root_fsync",
        "final_inventory",
        "accepted_reread",
        "second_pathname_revalidation",
        "adapter_exit_first",
        "adapter_exit_middle",
        "adapter_exit_last",
        "capability_eligibility",
        "capability_registry_insertion",
        "result_handoff",
    )
    lifecycle = tuple(
        f"nonwriter|{instance}|{position}|{failure}"
        for instance in lifecycle_instances
        for position in positions
        for failure in failures
    ) + tuple(
        f"accepted_writer|{stage}|{position}|{failure}"
        for stage in writer_stages
        for position in positions
        for failure in failures
    )
    race_points = (
        "before_leaf_create",
        "before_first_checkpoint_write",
        "before_first_revalidation",
        "after_first_revalidation",
        "before_second_revalidation",
    )
    race_components = ("level_a", "level_b", "requested_parent", "scratch_leaf")
    attacks = ("directory_replacement", "symlink_substitution")
    race = tuple(
        f"{point}|{component}|{attack}"
        for point in race_points
        for component in race_components
        if point != "before_leaf_create" or component != "scratch_leaf"
        for attack in attacks
    )
    segment = tuple(
        f"{stage}|{position}|{failure}"
        for stage in ("segment_mkdir", "segment_root_fsync", "segment_open", "segment_identity")
        for position in positions
        for failure in failures
    )
    descriptor = tuple(
        f"hook|{descriptor_position}|{position}|{failure}"
        for descriptor_position in ("first", "middle", "last")
        for position in positions
        for failure in ("oserror", "keyboard_interrupt")
    ) + tuple(
        f"real_close|{descriptor_position}|post_close_oserror"
        for descriptor_position in ("first", "middle", "last")
    )
    actual_writer = tuple(
        f"{case.role}|{case.substage}|{case.position}|{case.failure_kind}"
        for case in _P2C_WRITER_CASES
    )
    actual_qualification = tuple(
        f"{case.stage}|{case.position}|{case.failure_kind}" for case in _P2C_QUALIFICATION_CASES
    )
    actual_lifecycle = tuple(
        f"nonwriter|{case.instance}|{case.position}|{case.failure_kind}"
        for case in _P2C_LIFECYCLE_CASES
    ) + tuple(
        f"accepted_writer|{case.substage}|{case.position}|{case.failure_kind}"
        for case in _P2C_WRITER_CASES
        if case.role == "accepted"
    )
    actual_race = tuple(f"{case.point}|{case.component}|{case.attack}" for case in _P2C_RACE_CASES)
    actual_segment = tuple(
        f"{case.stage}|{case.position}|{case.failure_kind}" for case in _P2C_SEGMENT_ADOPTION_CASES
    )
    assert actual_writer == writer, "actual writer parameter source changed"
    assert actual_qualification == qualification, "actual qualification parameter source changed"
    assert actual_lifecycle == lifecycle, "actual lifecycle parameter source changed"
    assert actual_race == race, "actual race parameter source changed"
    assert actual_segment == segment, "actual segment-adoption parameter source changed"
    observed = (
        (actual_writer, "add1c0537bfd98c2785e575d3bf5290a361bbf3c550d6a572b0cc71b963d719b"),
        (
            actual_qualification,
            "ef0ace45d2409a0a4b48a40c948116d3911bec4f712cc762226b7c1b5a516a99",
        ),
        (
            actual_lifecycle,
            "458093f14c4450a07da9ec8921bb0dab9e010fda453f9472b48d016ac8611fc0",
        ),
        (actual_race, "11bea4f2e766ed0591f0f5e54041edc6284f91957f621bcc1685be3569efab8c"),
        (
            actual_segment,
            "0537a913eba6e951a49008211bb9dbf5faebbf24eba114762e88f97c205af1dd",
        ),
        (descriptor, "91e18e0a9b4f112bef3b5fc771293f26e6e5241983afb6f4761ed6507429ff19"),
    )
    assert tuple((len(keys), _packet2c_key_digest(keys)) for keys, _ in observed) == tuple(
        (len(keys), digest) for keys, digest in observed
    )


@pytest.mark.parametrize(
    "raw",
    (
        "",
        "/",
        "relative",
        "//tmp/scratch",
        "/tmp//scratch",
        "/tmp/scratch/",
        "/tmp/./scratch",
        "/tmp/../scratch",
        "/tmp/scratch\\escape",
        "/tmp/scratch\0escape",
    ),
)
def test_packet2c_scratch_path_rejects_noncanonical_raw_spelling(raw: str) -> None:
    adapter = TypeAdapter(G2OptimizerScratchDirectory)
    with pytest.raises(ValidationError):
        adapter.validate_python(raw, strict=True)
    with pytest.raises(ValidationError):
        adapter.validate_json(
            G2ScratchAuditRequest(
                request_kind="scratch_audit",
                root=adapter.validate_python("/tmp/x", strict=True),
            )
            .model_dump_json()
            .replace("/tmp/x", raw),
            strict=True,
        )


def test_packet2c_scratch_path_accepts_canonical_str_path_and_json(tmp_path: Path) -> None:
    adapter = TypeAdapter(G2OptimizerScratchDirectory)
    canonical = tmp_path / "canonical-scratch"
    assert adapter.validate_python(str(canonical), strict=True) == canonical
    assert adapter.validate_python(canonical, strict=True) == canonical
    request = G2ScratchAuditRequest(request_kind="scratch_audit", root=canonical)
    assert (
        G2ScratchAuditRequest.model_validate_json(request.model_dump_json(), strict=True) == request
    )


def test_packet2c_required_runtime_control_executes_live_qualification(tmp_path: Path) -> None:
    assert os.replace not in os.supports_dir_fd
    assert os.scandir not in os.supports_dir_fd
    assert os.rename in os.supports_dir_fd
    root = tmp_path / "qualified"
    with evaluator._ScratchAdapter(root) as adapter:
        assert adapter.qualified
        assert adapter.inventory() == ()
        assert stat.S_IMODE(os.fstat(adapter.root_fd).st_mode) == 0o700


def _packet2c_qualification_attempt(
    root: Path,
    case: _P2CQualificationCase,
    notify_hook: Callable[[bytes], None] | None = None,
) -> None:
    reached = False

    def inject(stage: str, position: evaluator._FaultPosition) -> None:
        nonlocal reached
        if reached or (stage, position) != (case.stage, case.position):
            return
        reached = True
        if notify_hook is not None:
            notify_hook(
                _packet2c_abrupt_wire(
                    _P2CQualificationAbruptToken(
                        token_kind="qualification",
                        matrix_key=f"{case.stage}|{case.position}|process_exit",
                        stage=case.stage,
                        position=case.position,
                        consumed_public_call=True,
                        schedule_count=0,
                        operator_count=0,
                        integrator_count=0,
                        registry_count=0,
                        fft_count=0,
                        numerical_field_count=0,
                        receipt_count=0,
                        reservation_count=0,
                        result_count=0,
                        capability_count=0,
                        failure_record_count=0,
                        operation_prefix=(f"{stage}:{position}",),
                        child_pid=os.getpid(),
                        exit_code=84,
                    )
                )
            )
        if case.failure_kind == "process_exit":
            os._exit(84)
        if case.failure_kind == "keyboard_interrupt":
            raise KeyboardInterrupt("Packet2C qualification interruption")
        raise OSError("Packet2C qualification fault")

    original = evaluator._scratch_fault_barrier
    evaluator._scratch_fault_barrier = inject
    context = G2OptimizerEvaluatorContext()
    try:
        with context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    finally:
        evaluator._scratch_fault_barrier = original
        if reached:
            assert context.ledger().checkpointed_adjoint_call == 1
            assert context._pending_receipt is None
            assert context._pending_capability is None
    if not reached:
        raise AssertionError("Packet2C qualification hook was not reached")


def _packet2c_qualification_exit_child(
    case_json: str,
    root_text: str,
    connection: Connection,
) -> None:
    case = _P2CQualificationCase.model_validate_json(case_json, strict=True)
    root = TypeAdapter(G2OptimizerScratchDirectory).validate_python(root_text, strict=True)
    try:
        _packet2c_qualification_attempt(root, case, connection.send)
    finally:
        connection.close()


def _packet2c_qualification_expected_inventory(
    case: _P2CQualificationCase,
) -> tuple[str, ...]:
    probe_directory = ".packet2c-qualification/"
    temporary = ".packet2c-qualification/.probe.tmp"
    destination = ".packet2c-qualification/probe.bin"
    stage_index = _P2C_QUALIFICATION_STAGES.index(case.stage)
    root_mkdir_index = _P2C_QUALIFICATION_STAGES.index("requested_root_mkdir")
    probe_mkdir_index = _P2C_QUALIFICATION_STAGES.index("qualification_mkdir")
    temporary_index = _P2C_QUALIFICATION_STAGES.index("qualification_temporary_open")
    replace_index = _P2C_QUALIFICATION_STAGES.index("qualification_replace")
    unlink_index = _P2C_QUALIFICATION_STAGES.index("qualification_unlink")
    rmdir_index = _P2C_QUALIFICATION_STAGES.index("qualification_rmdir")
    completed = case.position == "after"
    if stage_index < root_mkdir_index or (stage_index == root_mkdir_index and not completed):
        return ()
    if stage_index < probe_mkdir_index or (stage_index == probe_mkdir_index and not completed):
        return ()
    if stage_index < temporary_index or (stage_index == temporary_index and not completed):
        return (probe_directory,)
    if stage_index < replace_index or (stage_index == replace_index and not completed):
        return (probe_directory, temporary)
    if stage_index < unlink_index or (stage_index == unlink_index and not completed):
        return (probe_directory, destination)
    if stage_index < rmdir_index or (stage_index == rmdir_index and not completed):
        return (probe_directory,)
    return ()


def _assert_packet2c_qualification_namespace(
    root: Path,
    case: _P2CQualificationCase,
) -> None:
    expected = _packet2c_qualification_expected_inventory(case)
    if not _packet2c_root_exists(root):
        assert expected == ()
        return
    assert _packet2c_inventory(root) == expected
    temporary = ".packet2c-qualification/.probe.tmp"
    destination = ".packet2c-qualification/probe.bin"
    if temporary in expected:
        expected_length = 0
        write_index = _P2C_QUALIFICATION_STAGES.index("qualification_write")
        stage_index = _P2C_QUALIFICATION_STAGES.index(case.stage)
        if stage_index > write_index or (stage_index == write_index and case.position == "after"):
            expected_length = len(b"packet2c")
        temporary_bytes = _packet2c_read_now(root, temporary)
        assert len(temporary_bytes) == expected_length
        assert b"packet2c".startswith(temporary_bytes)
    if destination in expected:
        assert _packet2c_read_now(root, destination) == b"packet2c"


@pytest.mark.parametrize(
    "case",
    _P2C_QUALIFICATION_CASES,
    ids=lambda case: f"{case.stage}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair_r4_qualification_matrix(
    tmp_path: Path,
    case: _P2CQualificationCase,
) -> None:
    root = tmp_path / f"qualification-{case.stage}-{case.position}-{case.failure_kind}"
    if case.failure_kind != "process_exit":
        expected = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
        with pytest.raises(expected):
            _packet2c_qualification_attempt(root, case)
        _assert_packet2c_qualification_namespace(root, case)
        return
    witness = tmp_path / f"qualification-witness-{case.stage}-{case.position}.bin"
    witness.write_bytes(b"Packet2C qualification witness")
    witness_observation = _packet2c_observe_now(tmp_path)
    witness_identity = next(
        observation for observation in witness_observation if observation.spelling == witness.name
    )
    spawn = multiprocessing.get_context("spawn")
    receive, send = spawn.Pipe(duplex=False)
    process = spawn.Process(
        target=_packet2c_qualification_exit_child,
        args=(case.model_dump_json(), str(root), send),
    )
    process.start()
    assert process.pid is not None
    send.close()
    assert receive.poll(20.0)
    token = _packet2c_receive_abrupt_token(receive, "qualification", process.pid)
    assert isinstance(token, _P2CQualificationAbruptToken)
    assert (token.stage, token.position) == (case.stage, case.position)
    process.join(20.0)
    assert process.exitcode == 84
    _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
    receive.close()
    process.close()
    _assert_packet2c_qualification_namespace(root, case)
    witness_after = next(
        observation
        for observation in _packet2c_observe_now(tmp_path)
        if observation.spelling == witness.name
    )
    assert witness_after == witness_identity


@pytest.mark.parametrize(
    "case",
    _P2C_WRITER_CASES,
    ids=lambda case: f"{case.role}-{case.substage}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair_r1_writer_matrix(
    tmp_path: Path,
    case: _P2CWriterCase,
) -> None:
    root = tmp_path / f"writer-{case.role}-{case.substage}-{case.position}-{case.failure_kind}"
    if case.failure_kind == "process_exit":
        spawn = multiprocessing.get_context("spawn")
        receive, send = spawn.Pipe(duplex=False)
        process = spawn.Process(
            target=_packet2c_writer_exit_child,
            args=(case.model_dump_json(), str(root), send),
        )
        process.start()
        assert process.pid is not None
        send.close()
        assert receive.poll(20.0)
        token = _packet2c_receive_abrupt_token(receive, "writer", process.pid)
        assert isinstance(token, _P2CWriterAbruptToken)
        assert (token.role, token.substage, token.position) == (
            case.role,
            case.substage,
            case.position,
        )
        process.join(20.0)
        assert process.exitcode == 83
        _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
        receive.close()
        process.close()
        _assert_packet2c_writer_namespace(root, case, abrupt=True)
        return
    expected: type[BaseException] = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
    if case.role == "failure_record":
        expected = ValueError
    if case.substage in ("cleanup_unlink", "cleanup_fsync"):
        expected = ValueError if case.role == "failure_record" else OSError
    with pytest.raises(expected) as exception_info:
        _packet2c_writer_attempt(root, case)
    if case.substage in ("cleanup_unlink", "cleanup_fsync"):
        expected_note = (
            "failure_record_write_failure" if case.role == "failure_record" else "Packet2C writer"
        )
        assert any(expected_note in note for note in exception_info.value.__notes__)
    _assert_packet2c_writer_namespace(root, case, abrupt=False)


def test_packet2c_repair_r2_atomic_writer_handles_short_writes_and_rejects_zero_progress(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_write = os.write
    calls = 0

    def short_write(file_fd: int, content: memoryview | bytes) -> int:
        nonlocal calls
        calls += 1
        bounded = content[: max(1, len(content) // 2)]
        return original_write(file_fd, bounded)

    monkeypatch.setattr(os, "write", short_write)
    root = tmp_path / "short-write"
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert "adjoint-result.json" in _packet2c_inventory(root)
    assert calls > 3

    def zero_write(file_fd: int, content: memoryview | bytes) -> int:
        del file_fd, content
        return 0

    monkeypatch.setattr(os, "write", zero_write)
    with pytest.raises(OSError, match="no progress"):
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(
                context,
                _packet2c_adjoint_request(tmp_path / "zero-write"),
            )


def _packet2c_adjoint_request(root: Path) -> G2ObjectiveAdjointRequest:
    config = _integration_config(step_count=4)
    initial = _on_manifold(config, _dense_field(config), 100.0)
    return G2ObjectiveAdjointRequest(
        request_kind="checkpointed_adjoint",
        covector_kind="objective_enstrophy",
        trajectory_context=_trajectory_context(config),
        optimized_initial_field_id="packet2c_lifecycle",
        optimized_initial_field=freeze_optimizer_fourier_field(initial),
        target_enstrophy=100.0,
        structure_tolerance=1.0e-12,
        checkpoint_policy=G2ProductionCheckpointPolicy(policy_kind="production_sqrt"),
        scratch_directory=root,
    )


def _packet2c_lifecycle_stage(instance: _P2CLifecycleInstance) -> str:
    if instance == "segment_open_identity":
        return "segment_identity"
    return instance


def _packet2c_lifecycle_attempt(
    root: Path,
    case: _P2CLifecycleCase,
    notify_hook: Callable[[bytes], None] | None = None,
    break_failure_writer: bool = False,
) -> int:
    reached = False
    failure_writer_reached = False
    target = _packet2c_lifecycle_stage(case.instance)

    def inject(stage: str, position: evaluator._FaultPosition) -> None:
        nonlocal reached
        if reached or (stage, position) != (target, case.position):
            return
        reached = True
        if notify_hook is not None:
            broad_phase: Literal["initial_validation", "cleanup"] = (
                "initial_validation"
                if case.instance in {"segment_mkdir", "segment_root_fsync", "segment_open_identity"}
                else "cleanup"
            )
            notify_hook(
                _packet2c_abrupt_wire(
                    _P2CLifecycleAbruptToken(
                        token_kind="lifecycle",
                        matrix_key=f"{case.instance}|{case.position}|process_exit",
                        broad_phase=broad_phase,
                        instance=case.instance,
                        lifecycle_coordinates=target,
                        position=case.position,
                        consumed_public_call=True,
                        scientific_progress=(
                            "pre_numerical"
                            if broad_phase == "initial_validation"
                            else "adjoint_complete"
                        ),
                        filesystem_prefix=_packet2c_lifecycle_base_inventory(
                            case.instance,
                            case.position,
                        ),
                        receipt_state=(
                            "one_pending" if context._pending_receipt is not None else "absent"
                        ),
                        operation_prefix=(f"{case.instance}:{position}",),
                        child_pid=os.getpid(),
                        exit_code=85,
                    )
                )
            )
        if case.failure_kind == "process_exit":
            os._exit(85)
        if case.failure_kind == "keyboard_interrupt":
            raise KeyboardInterrupt("Packet2C lifecycle interruption")
        raise OSError("Packet2C lifecycle fault")

    def break_writer(
        role: evaluator._WriterRole,
        substage: evaluator._WriterSubstage,
        position: evaluator._FaultPosition,
        file_fd: evaluator._FileDescriptor | None,
    ) -> None:
        nonlocal failure_writer_reached
        del file_fd
        if (role, substage, position) == ("failure_record", "parent_open", "before"):
            failure_writer_reached = True
            raise OSError("Packet2C broken failure writer")

    original = evaluator._scratch_fault_barrier
    original_writer = evaluator._atomic_writer_barrier
    evaluator._scratch_fault_barrier = inject
    if break_failure_writer:
        evaluator._atomic_writer_barrier = break_writer
    context = G2OptimizerEvaluatorContext()
    try:
        try:
            with context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        except BaseException as error:
            assert context.ledger().checkpointed_adjoint_call == 1
            if break_failure_writer:
                assert failure_writer_reached
                assert any(
                    "failure record could not be written" in note for note in error.__notes__
                )
            raise
    finally:
        evaluator._scratch_fault_barrier = original
        evaluator._atomic_writer_barrier = original_writer
    if not reached:
        raise AssertionError("Packet2C lifecycle hook was not reached")
    return context.ledger().checkpointed_adjoint_call


def _packet2c_lifecycle_exit_child(
    case_json: str,
    root_text: str,
    connection: Connection,
) -> None:
    case = _P2CLifecycleCase.model_validate_json(case_json, strict=True)
    root = TypeAdapter(G2OptimizerScratchDirectory).validate_python(root_text, strict=True)
    try:
        _packet2c_lifecycle_attempt(root, case, connection.send)
    finally:
        connection.close()


_P2C_RAW_PATHS: tuple[ArtifactPath, ...] = (
    "segment-checkpoints/state-00000000.c16",
    "segment-checkpoints/state-00000002.c16",
    "segment-checkpoints/state-00000004.c16",
)


def _packet2c_lifecycle_base_inventory(
    instance: _P2CLifecycleInstance,
    position: _P2CFaultPosition,
) -> tuple[str, ...]:
    segment = "segment-checkpoints/"
    manifest = "segment-checkpoints/checkpoint-manifest.json"
    precleanup = "adjoint-precleanup.json"
    accepted = "adjoint-result.json"
    after = position == "after"
    if instance == "segment_mkdir":
        return (segment,) if after else ()
    if instance in ("segment_root_fsync", "segment_open_identity"):
        return (segment,)
    if instance == "checkpoint_unlink_first":
        raw = _P2C_RAW_PATHS[1:] if after else _P2C_RAW_PATHS
        return tuple(sorted((precleanup, segment, manifest, *raw)))
    if instance == "checkpoint_unlink_interior":
        raw = _P2C_RAW_PATHS[2:] if after else _P2C_RAW_PATHS[1:]
        return tuple(sorted((precleanup, segment, manifest, *raw)))
    if instance == "checkpoint_unlink_last":
        raw = () if after else _P2C_RAW_PATHS[2:]
        return tuple(sorted((precleanup, segment, manifest, *raw)))
    if instance == "checkpoint_manifest_unlink":
        suffix = () if after else (manifest,)
        return tuple(sorted((precleanup, segment, *suffix)))
    if instance in ("segment_cleanup_fsync", "segment_rmdir"):
        suffix = () if instance == "segment_rmdir" and after else (segment,)
        return tuple(sorted((precleanup, *suffix)))
    if instance in ("segment_removal_root_fsync", "first_pathname_revalidation"):
        return (precleanup,)
    if instance == "precleanup_unlink":
        return (accepted,) if after else (precleanup, accepted)
    return (accepted,)


def _packet2c_failure_record_expected(instance: _P2CLifecycleInstance) -> bool:
    return _P2C_LIFECYCLE_INSTANCES.index(instance) < _P2C_LIFECYCLE_INSTANCES.index(
        "adapter_exit_first"
    )


def _assert_packet2c_exact_namespace(
    root: Path,
    expected: tuple[str, ...],
) -> None:
    observed = _packet2c_inventory(root)
    assert observed == tuple(sorted(expected))
    field_bytes = 3 * 6**3 * 16
    raw_bytes = 0
    raw_count = 0
    artifact_by_path = {
        artifact.spelling.removesuffix("/"): artifact for artifact in _packet2c_observe_now(root)
    }
    for relative in observed:
        normalized = relative.removesuffix("/")
        artifact = artifact_by_path[normalized]
        if relative.endswith("/"):
            assert artifact.artifact_kind == "directory"
        else:
            assert artifact.artifact_kind == "file"
        if relative.endswith(".c16"):
            assert artifact.byte_length == field_bytes
            raw_bytes += artifact.byte_length
            raw_count += 1
        elif relative == "adjoint-result.json":
            content = _packet2c_read_now(root, relative)
            record = G2AcceptedAdjointEnvelope.model_validate_json(content, strict=True)
            assert (
                sha256(record.model_dump_json().encode("utf-8")).hexdigest()
                == sha256(content).hexdigest()
            )
        elif relative == "adjoint-precleanup.json":
            G2PrecleanupAdjointRecord.model_validate_json(
                _packet2c_read_now(root, relative), strict=True
            )
        elif relative == "adjoint-failure.json":
            evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(
                _packet2c_read_now(root, relative), strict=True
            )
        elif relative.endswith("checkpoint-manifest.json"):
            G2CheckpointManifest.model_validate_json(
                _packet2c_read_now(root, relative), strict=True
            )
    assert raw_bytes == raw_count * field_bytes


@pytest.mark.parametrize(
    "case",
    tuple(case for case in _P2C_LIFECYCLE_CASES if case.failure_kind != "process_exit"),
    ids=lambda case: f"{case.instance}-{case.position}-{case.failure_kind}",
)
def test_packet2c_nonwriter_lifecycle_ordinary_and_baseexception_matrix(
    tmp_path: Path,
    case: _P2CLifecycleCase,
) -> None:
    root = tmp_path / f"lifecycle-{case.instance}-{case.position}-{case.failure_kind}"
    witness = tmp_path / f"ordinary-witness-{case.instance}-{case.position}-{case.failure_kind}.bin"
    witness.write_bytes(b"Packet2C external witness")
    witness_identity = next(
        artifact
        for artifact in _packet2c_observe_now(tmp_path)
        if artifact.spelling == witness.name
    )
    expected = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
    with pytest.raises(expected):
        _packet2c_lifecycle_attempt(root, case)
    base_inventory = _packet2c_lifecycle_base_inventory(case.instance, case.position)
    expected_inventory = base_inventory
    if _packet2c_failure_record_expected(case.instance):
        expected_inventory = (*base_inventory, "adjoint-failure.json")
    _assert_packet2c_exact_namespace(root, expected_inventory)
    assert (
        next(
            artifact
            for artifact in _packet2c_observe_now(tmp_path)
            if artifact.spelling == witness.name
        )
        == witness_identity
    )
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert audit.authority == "audit_only"
    assert not audit.durability_proven_after_process_loss
    expected_audit = (
        G2ScratchAuditFailure
        if _packet2c_failure_record_expected(case.instance)
        else G2ScratchAuditAccepted
    )
    assert isinstance(audit, expected_audit)


@pytest.mark.parametrize(
    "case",
    tuple(
        case
        for case in _P2C_LIFECYCLE_CASES
        if case.failure_kind != "process_exit" and _packet2c_failure_record_expected(case.instance)
    ),
    ids=lambda case: f"broken-failure-writer-{case.instance}-{case.position}-{case.failure_kind}",
)
def test_packet2c_nonwriter_lifecycle_broken_failure_writer_retains_base_inventory(
    tmp_path: Path,
    case: _P2CLifecycleCase,
) -> None:
    root = tmp_path / f"broken-failure-{case.instance}-{case.position}-{case.failure_kind}"
    witness = tmp_path / f"broken-witness-{case.instance}-{case.position}-{case.failure_kind}.bin"
    witness.write_bytes(b"Packet2C external witness")
    witness_identity = next(
        artifact
        for artifact in _packet2c_observe_now(tmp_path)
        if artifact.spelling == witness.name
    )
    expected = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
    with pytest.raises(expected):
        _packet2c_lifecycle_attempt(root, case, break_failure_writer=True)
    _assert_packet2c_exact_namespace(
        root,
        _packet2c_lifecycle_base_inventory(case.instance, case.position),
    )
    assert (
        next(
            artifact
            for artifact in _packet2c_observe_now(tmp_path)
            if artifact.spelling == witness.name
        )
        == witness_identity
    )


@pytest.mark.parametrize(
    "case",
    tuple(case for case in _P2C_LIFECYCLE_CASES if case.failure_kind == "process_exit"),
    ids=lambda case: f"{case.instance}-{case.position}-process-exit",
)
def test_packet2c_nonwriter_lifecycle_abrupt_process_matrix(
    tmp_path: Path,
    case: _P2CLifecycleCase,
) -> None:
    root = tmp_path / f"lifecycle-exit-{case.instance}-{case.position}"
    witness = tmp_path / f"witness-{case.instance}-{case.position}.bin"
    witness.write_bytes(b"Packet2C external witness")
    witness_identity = next(
        artifact
        for artifact in _packet2c_observe_now(tmp_path)
        if artifact.spelling == witness.name
    )
    spawn = multiprocessing.get_context("spawn")
    receive, send = spawn.Pipe(duplex=False)
    process = spawn.Process(
        target=_packet2c_lifecycle_exit_child,
        args=(case.model_dump_json(), str(root), send),
    )
    process.start()
    assert process.pid is not None
    send.close()
    assert receive.poll(20.0)
    token = _packet2c_receive_abrupt_token(receive, "lifecycle", process.pid)
    assert isinstance(token, _P2CLifecycleAbruptToken)
    assert (token.instance, token.position) == (case.instance, case.position)
    process.join(20.0)
    assert process.exitcode == 85
    _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
    receive.close()
    process.close()
    _assert_packet2c_exact_namespace(
        root,
        _packet2c_lifecycle_base_inventory(case.instance, case.position),
    )
    assert (
        next(
            artifact
            for artifact in _packet2c_observe_now(tmp_path)
            if artifact.spelling == witness.name
        )
        == witness_identity
    )
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert audit.authority == "audit_only"
    assert not audit.durability_proven_after_process_loss
    base_inventory = _packet2c_lifecycle_base_inventory(case.instance, case.position)
    if "adjoint-result.json" in base_inventory and "adjoint-precleanup.json" in base_inventory:
        assert isinstance(audit, G2ScratchAuditAcceptedAndPrecleanup)
    elif "adjoint-result.json" in base_inventory:
        assert isinstance(audit, G2ScratchAuditAccepted)
    elif "adjoint-precleanup.json" in base_inventory:
        assert isinstance(audit, G2ScratchAuditPrecleanup)
    else:
        assert isinstance(audit, G2ScratchAuditInvalid)


@pytest.mark.parametrize(
    "case",
    _P2C_LIFECYCLE_CASES,
    ids=lambda case: f"{case.instance}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair_r5_nonwriter_lifecycle_matrix(
    tmp_path: Path,
    case: _P2CLifecycleCase,
) -> None:
    root = tmp_path / f"lifecycle-{case.instance}-{case.position}-{case.failure_kind}"
    if case.failure_kind == "process_exit":
        spawn = multiprocessing.get_context("spawn")
        receive, send = spawn.Pipe(duplex=False)
        process = spawn.Process(
            target=_packet2c_lifecycle_exit_child,
            args=(case.model_dump_json(), str(root), send),
        )
        process.start()
        assert process.pid is not None
        send.close()
        assert receive.poll(20.0)
        token = _packet2c_receive_abrupt_token(receive, "lifecycle", process.pid)
        assert isinstance(token, _P2CLifecycleAbruptToken)
        assert (token.instance, token.position) == (case.instance, case.position)
        process.join(20.0)
        assert process.exitcode == 85
        _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
        receive.close()
        process.close()
        _assert_packet2c_exact_namespace(
            root,
            _packet2c_lifecycle_base_inventory(case.instance, case.position),
        )
        return
    expected = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
    with pytest.raises(expected):
        _packet2c_lifecycle_attempt(root, case)
    base = _packet2c_lifecycle_base_inventory(case.instance, case.position)
    failure = ("adjoint-failure.json",) if _packet2c_failure_record_expected(case.instance) else ()
    _assert_packet2c_exact_namespace(root, (*base, *failure))


def _packet2c_snapshot_tree(root: Path) -> tuple[tuple[str, bytes | None], ...]:
    return tuple(
        (artifact.spelling, artifact.exact_bytes) for artifact in _packet2c_observe_now(root)
    )


def test_packet2c_repair_r9_audit_loader_is_read_only_and_never_returns_authority(
    tmp_path: Path,
) -> None:
    root = tmp_path / "audit-accepted"
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    before = _packet2c_snapshot_tree(root)
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    after = _packet2c_snapshot_tree(root)
    assert isinstance(audit, G2ScratchAuditAccepted)
    assert before == after
    assert audit.authority == "audit_only"
    assert not audit.durability_proven_after_process_loss
    assert audit.accepted_file_sha256 == result.accepted_file_sha256
    forbidden = {"capability", "terminal_state", "terminal_covector", "initial_covector"}
    assert not (forbidden & set(type(audit).model_fields))
    with pytest.raises(ValidationError):
        G2OptimizerFixedEnstrophyGeometryRequest.model_validate(
            {
                "request_kind": "optimizer_fixed_enstrophy_geometry",
                "adjoint_result": audit,
                "metric": G2ProductionH1Metric(metric_kind="h1", length_scale=1.0),
                "structure_tolerance": 1.0e-12,
            },
            strict=True,
        )


def test_packet2c_audit_loader_distinguishes_precleanup_and_two_record_state(
    tmp_path: Path,
) -> None:
    accepted_root = tmp_path / "audit-seed"
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(accepted_root))
    payload = result.accepted_envelope.payload
    precleanup = G2PrecleanupAdjointRecord(
        lifecycle="precleanup",
        payload=payload,
        payload_sha256=result.accepted_envelope.payload_sha256,
    )
    precleanup_root = tmp_path / "audit-precleanup"
    precleanup_root.mkdir(mode=0o700)
    copied_payload = payload.model_copy(
        update={"scratch": payload.scratch.model_copy(update={"root": precleanup_root})}
    )
    copied_payload_sha = sha256(copied_payload.model_dump_json().encode("utf-8")).hexdigest()
    rebound_precleanup = precleanup.model_copy(
        update={"payload": copied_payload, "payload_sha256": copied_payload_sha}
    )
    (precleanup_root / "adjoint-precleanup.json").write_bytes(
        rebound_precleanup.model_dump_json().encode("utf-8")
    )
    before = _packet2c_snapshot_tree(precleanup_root)
    precleanup_audit = audit_g2_scratch(
        G2ScratchAuditRequest(request_kind="scratch_audit", root=precleanup_root)
    )
    assert isinstance(precleanup_audit, G2ScratchAuditPrecleanup)
    assert _packet2c_snapshot_tree(precleanup_root) == before

    accepted_envelope = result.accepted_envelope.model_copy(
        update={"payload": copied_payload, "payload_sha256": copied_payload_sha}
    )
    (precleanup_root / "adjoint-result.json").write_bytes(
        accepted_envelope.model_dump_json().encode("utf-8")
    )
    two_record_audit = audit_g2_scratch(
        G2ScratchAuditRequest(request_kind="scratch_audit", root=precleanup_root)
    )
    assert isinstance(two_record_audit, G2ScratchAuditAcceptedAndPrecleanup)
    assert two_record_audit.authority == "audit_only"


def test_packet2c_audit_loader_rejects_corrupt_extra_copied_and_symlinked_state(
    tmp_path: Path,
) -> None:
    source_root = tmp_path / "audit-source"
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(source_root))
    accepted_bytes = _packet2c_read_now(source_root, "adjoint-result.json")

    corrupt_root = tmp_path / "audit-corrupt"
    corrupt_root.mkdir(mode=0o700)
    (corrupt_root / "adjoint-result.json").write_bytes(accepted_bytes[:-1])
    assert isinstance(
        audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=corrupt_root)),
        G2ScratchAuditInvalid,
    )

    copied_root = tmp_path / "audit-copied"
    copied_root.mkdir(mode=0o700)
    (copied_root / "adjoint-result.json").write_bytes(accepted_bytes)
    assert isinstance(
        audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=copied_root)),
        G2ScratchAuditInvalid,
    )

    (source_root / ".interrupted.tmp-1").write_bytes(b"forensic")
    assert isinstance(
        audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=source_root)),
        G2ScratchAuditInvalid,
    )

    symlink_root = tmp_path / "audit-link"
    symlink_root.symlink_to(source_root, target_is_directory=True)
    assert isinstance(
        audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=symlink_root)),
        G2ScratchAuditInvalid,
    )


def test_packet2c_audit_loader_reports_typed_failure(tmp_path: Path) -> None:
    root = tmp_path / "audit-failure"
    original = evaluator._scratch_fault_barrier

    def fail_inventory(stage: str, position: evaluator._FaultPosition) -> None:
        if (stage, position) == ("final_inventory", "before"):
            raise OSError("Packet2C typed audit failure")

    evaluator._scratch_fault_barrier = fail_inventory
    try:
        with G2OptimizerEvaluatorContext() as context:
            with pytest.raises(OSError, match="typed audit failure"):
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    finally:
        evaluator._scratch_fault_barrier = original
    before = _packet2c_snapshot_tree(root)
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(audit, G2ScratchAuditFailure)
    assert audit.failure_kind == "operational"
    assert audit.phase == "cleanup"
    assert audit.failure_point.point_kind == "lifecycle"
    assert audit.failure_point.instance == "final_inventory"
    assert audit.failure_point.position == "before"
    assert _packet2c_snapshot_tree(root) == before


@pytest.mark.parametrize(
    "walk_stage", ("initial_parent", "first_revalidation", "second_revalidation")
)
@pytest.mark.parametrize("failure_mode", ("syscall", "identity_mismatch"))
def test_packet2c_component_index_faults_cover_complete_path_chain(
    tmp_path: Path,
    walk_stage: evaluator._PathWalkStage,
    failure_mode: Literal["syscall", "identity_mismatch"],
) -> None:
    template = tmp_path / "level-a" / "level-b" / "requested-parent"
    template.mkdir(parents=True)
    component_count = len((template / "scratch-leaf").parts)
    reached_ordinals: list[int] = []
    for target_ordinal in range(component_count):
        root = template / f"scratch-{walk_stage}-{failure_mode}-{target_ordinal}"
        reached = False

        def inject(
            stage: evaluator._PathWalkStage,
            component_index: int,
            component: str,
            identity: evaluator._ScratchIdentity,
            ordinal: int = target_ordinal,
        ) -> evaluator._ScratchIdentity:
            nonlocal reached
            del component
            if reached or (stage, component_index) != (walk_stage, ordinal):
                return identity
            reached = True
            reached_ordinals.append(component_index)
            if failure_mode == "syscall":
                raise OSError("Packet2C component syscall fault")
            return (identity[0], identity[1] + 1)

        original = evaluator._scratch_component_barrier
        evaluator._scratch_component_barrier = inject
        context = G2OptimizerEvaluatorContext()
        try:
            with pytest.raises(OSError):
                with context:
                    evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        finally:
            evaluator._scratch_component_barrier = original
        assert reached
        assert context.ledger().checkpointed_adjoint_call == 1
        assert context._pending_capability is None
        assert context._pending_receipt is None
    assert reached_ordinals == list(range(component_count))


@pytest.mark.parametrize(
    "case",
    _P2C_RACE_CASES,
    ids=lambda case: f"{case.point}-{case.component}-{case.attack}",
)
def test_packet2c_repair_r8_race_matrix(
    tmp_path: Path,
    case: _P2CRaceCase,
) -> None:
    anchor = tmp_path / "retained-anchor"
    level_a = anchor / "level-a"
    level_b = level_a / "level-b"
    requested_parent = level_b / "requested-parent"
    root = requested_parent / "scratch-leaf"
    requested_parent.mkdir(parents=True)
    external = tmp_path / "external-target"
    external.mkdir()
    witness = external / "witness.bin"
    witness.write_bytes(b"unchanged-packet2c-witness")
    witness_identity = next(
        artifact
        for artifact in _packet2c_observe_now(external)
        if artifact.spelling == "witness.bin"
    )
    targets = {
        "level_a": level_a,
        "level_b": level_b,
        "requested_parent": requested_parent,
        "scratch_leaf": root,
    }
    target = targets[case.component]
    retained = target.with_name(f"{target.name}-retained")
    attack_parent_fd = os.open(
        target.parent,
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
    )
    attacked = False

    def attack() -> None:
        nonlocal attacked
        if attacked:
            return
        os.rename(
            target.name,
            retained.name,
            src_dir_fd=attack_parent_fd,
            dst_dir_fd=attack_parent_fd,
        )
        if case.attack == "directory_replacement":
            os.mkdir(target.name, dir_fd=attack_parent_fd)
        else:
            os.symlink(
                str(external),
                target.name,
                target_is_directory=True,
                dir_fd=attack_parent_fd,
            )
        attacked = True

    original_scratch = evaluator._scratch_fault_barrier
    original_writer = evaluator._atomic_writer_barrier

    def inject_scratch(stage: str, position: evaluator._FaultPosition) -> None:
        target_hook = {
            "before_leaf_create": ("requested_parent_fsync", "before"),
            "before_first_revalidation": ("first_pathname_revalidation", "before"),
            "after_first_revalidation": ("first_pathname_revalidation", "after"),
            "before_second_revalidation": ("second_pathname_revalidation", "before"),
        }.get(case.point)
        if target_hook == (stage, position):
            attack()

    def inject_writer(
        role: evaluator._WriterRole,
        substage: evaluator._WriterSubstage,
        position: evaluator._FaultPosition,
        file_fd: int | None,
    ) -> None:
        del file_fd
        if case.point == "before_first_checkpoint_write" and (role, substage, position) == (
            "raw",
            "parent_open",
            "before",
        ):
            attack()

    evaluator._scratch_fault_barrier = inject_scratch
    evaluator._atomic_writer_barrier = inject_writer
    try:
        with pytest.raises(OSError):
            with G2OptimizerEvaluatorContext() as context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    finally:
        evaluator._scratch_fault_barrier = original_scratch
        evaluator._atomic_writer_barrier = original_writer
    assert attacked
    assert (
        next(
            artifact
            for artifact in _packet2c_observe_now(external)
            if artifact.spelling == "witness.bin"
        )
        == witness_identity
    )
    assert tuple(artifact.spelling for artifact in _packet2c_observe_now(external)) == (
        "witness.bin",
    )
    try:
        os.unlink(target.name, dir_fd=attack_parent_fd)
    except IsADirectoryError:
        os.rmdir(target.name, dir_fd=attack_parent_fd)
    os.rename(
        retained.name,
        target.name,
        src_dir_fd=attack_parent_fd,
        dst_dir_fd=attack_parent_fd,
    )
    os.close(attack_parent_fd)


@pytest.mark.parametrize("descriptor_position", ("first", "middle", "last"))
@pytest.mark.parametrize("fault_position", ("before", "after"))
@pytest.mark.parametrize("failure_kind", ("oserror", "keyboard_interrupt"))
def test_packet2c_repair_r7_descriptor_close_matrix_barrier(
    tmp_path: Path,
    descriptor_position: Literal["first", "middle", "last"],
    fault_position: _P2CFaultPosition,
    failure_kind: Literal["oserror", "keyboard_interrupt"],
) -> None:
    foreign_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
    adapter = evaluator._ScratchAdapter(tmp_path / "descriptor-hook")
    adapter.__enter__()
    owned = tuple(reversed(adapter._chain.descriptors.open_descriptors))
    target_index = 0 if descriptor_position == "first" else len(owned) - 1
    if descriptor_position == "middle":
        target_index = len(owned) // 2
    target_fd = owned[target_index]
    before_count = 0
    close_counts: dict[int, int] = {}
    reached = False

    def inject(
        role: evaluator._DescriptorRole,
        file_fd: int,
        position: evaluator._FaultPosition,
    ) -> None:
        nonlocal before_count, reached
        del role
        if position == "before":
            current_index = before_count
            before_count += 1
        else:
            current_index = owned.index(file_fd)
            with pytest.raises(OSError):
                os.fstat(file_fd)
        close_counts[file_fd] = close_counts.get(file_fd, 0) + int(position == "after")
        if reached or (current_index, position) != (target_index, fault_position):
            return
        reached = True
        if failure_kind == "keyboard_interrupt":
            raise KeyboardInterrupt("Packet2C descriptor interruption")
        raise OSError("Packet2C descriptor fault")

    original = evaluator._descriptor_close_barrier
    evaluator._descriptor_close_barrier = inject
    expected = OSError if failure_kind == "oserror" else KeyboardInterrupt
    try:
        with pytest.raises(expected):
            adapter.close()
    finally:
        evaluator._descriptor_close_barrier = original
    assert reached
    assert not adapter._chain.descriptors.open_descriptors
    assert all(count == 1 for count in close_counts.values())
    for file_fd in owned:
        with pytest.raises(OSError):
            os.fstat(file_fd)
    assert os.fstat(foreign_fd).st_mode
    os.close(foreign_fd)
    assert target_fd in close_counts


@pytest.mark.parametrize("descriptor_position", ("first", "middle", "last"))
def test_packet2c_repair_r7_descriptor_close_matrix_real(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    descriptor_position: Literal["first", "middle", "last"],
) -> None:
    adapter = evaluator._ScratchAdapter(tmp_path / f"real-close-{descriptor_position}")
    adapter.__enter__()
    owned = tuple(reversed(adapter._chain.descriptors.open_descriptors))
    target_index = 0 if descriptor_position == "first" else len(owned) - 1
    if descriptor_position == "middle":
        target_index = len(owned) // 2
    original_close = os.close
    occurrence = 0

    def close_then_fail(file_fd: int) -> None:
        nonlocal occurrence
        current = occurrence
        occurrence += 1
        original_close(file_fd)
        if current == target_index:
            raise OSError("Packet2C post-close syscall fault")

    monkeypatch.setattr(os, "close", close_then_fail)
    with pytest.raises(OSError, match="post-close syscall fault"):
        adapter.close()
    assert not adapter._chain.descriptors.open_descriptors
    for file_fd in owned:
        with pytest.raises(OSError):
            os.fstat(file_fd)


@pytest.mark.parametrize("mutant", ("missing_flag", "parent_fsync", "existing_root"))
def test_packet2c_public_preflight_consumes_once_before_numerical_construction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant: Literal["missing_flag", "parent_fsync", "existing_root"],
) -> None:
    root = tmp_path / f"preflight-{mutant}"
    request = _packet2c_adjoint_request(root)
    if mutant == "missing_flag":
        monkeypatch.setattr(os, "O_NOFOLLOW", 0)
    elif mutant == "parent_fsync":
        original_barrier = evaluator._scratch_fault_barrier

        def fail_parent_fsync(stage: str, position: evaluator._FaultPosition) -> None:
            if (stage, position) == ("requested_parent_fsync", "before"):
                raise OSError("Packet2C parent fsync fault")
            original_barrier(stage, position)

        monkeypatch.setattr(evaluator, "_scratch_fault_barrier", fail_parent_fsync)
    else:
        root.mkdir(mode=0o700)
    construction_calls = 0

    def reject_integrator(*args: object, **kwargs: object) -> None:
        nonlocal construction_calls
        del args, kwargs
        construction_calls += 1
        raise AssertionError("Packet2C preflight constructed numerical machinery")

    monkeypatch.setattr(evaluator._CountingIntegrator, "__init__", reject_integrator)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises((OSError, FileExistsError)):
            evaluate_checkpointed_adjoint(context, request)
        assert context.ledger().checkpointed_adjoint_call == 1
    assert construction_calls == 0
    if mutant != "existing_root":
        assert not _packet2c_root_exists(root)
    assert "adjoint-failure.json" not in _packet2c_inventory(root)


def _packet2c_segment_adoption_attempt(
    root: Path,
    case: _P2CSegmentAdoptionCase,
    notify_hook: Callable[[bytes], None] | None = None,
) -> None:
    reached = False

    def inject(stage: str, position: evaluator._FaultPosition) -> None:
        nonlocal reached
        if reached or (stage, position) != (case.stage, case.position):
            return
        reached = True
        if notify_hook is not None:
            namespace_prefix = (
                ("segment-checkpoints/",)
                if case.stage != "segment_mkdir" or case.position == "after"
                else ()
            )
            notify_hook(
                _packet2c_abrupt_wire(
                    _P2CSegmentAdoptionAbruptToken(
                        token_kind="segment_adoption",
                        matrix_key=f"{case.stage}|{case.position}|process_exit",
                        stage=case.stage,
                        position=case.position,
                        consumed_public_call=True,
                        namespace_prefix=namespace_prefix,
                        numerical_progress="none",
                        receipt_state="absent",
                        operation_prefix=(f"{stage}:{position}",),
                        child_pid=os.getpid(),
                        exit_code=86,
                    )
                )
            )
        if case.failure_kind == "process_exit":
            os._exit(86)
        if case.failure_kind == "keyboard_interrupt":
            raise KeyboardInterrupt("Packet2C segment adoption interruption")
        raise OSError("Packet2C segment adoption fault")

    original = evaluator._scratch_fault_barrier
    evaluator._scratch_fault_barrier = inject
    context = G2OptimizerEvaluatorContext()
    try:
        try:
            with context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        except BaseException:
            assert context.ledger().checkpointed_adjoint_call == 1
            raise
    finally:
        evaluator._scratch_fault_barrier = original
    if not reached:
        raise AssertionError("Packet2C segment adoption hook was not reached")


def _packet2c_segment_adoption_exit_child(
    case_json: str,
    root_text: str,
    connection: Connection,
) -> None:
    case = _P2CSegmentAdoptionCase.model_validate_json(case_json, strict=True)
    root = TypeAdapter(G2OptimizerScratchDirectory).validate_python(root_text, strict=True)
    try:
        _packet2c_segment_adoption_attempt(root, case, connection.send)
    finally:
        connection.close()


@pytest.mark.parametrize(
    "case",
    _P2C_SEGMENT_ADOPTION_CASES,
    ids=lambda case: f"{case.stage}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair_r8_segment_adoption_matrix(
    tmp_path: Path,
    case: _P2CSegmentAdoptionCase,
) -> None:
    root = tmp_path / f"segment-adoption-{case.stage}-{case.position}-{case.failure_kind}"
    if case.failure_kind == "process_exit":
        spawn = multiprocessing.get_context("spawn")
        receive, send = spawn.Pipe(duplex=False)
        process = spawn.Process(
            target=_packet2c_segment_adoption_exit_child,
            args=(case.model_dump_json(), str(root), send),
        )
        process.start()
        assert process.pid is not None
        send.close()
        assert receive.poll(20.0)
        token = _packet2c_receive_abrupt_token(receive, "segment_adoption", process.pid)
        assert isinstance(token, _P2CSegmentAdoptionAbruptToken)
        assert (token.stage, token.position) == (case.stage, case.position)
        process.join(20.0)
        assert process.exitcode == 86
        _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
        receive.close()
        process.close()
        segment_exists = case.stage != "segment_mkdir" or case.position == "after"
        expected_inventory = ("segment-checkpoints/",) if segment_exists else ()
        _assert_packet2c_exact_namespace(root, expected_inventory)
        return
    expected = OSError if case.failure_kind == "oserror" else KeyboardInterrupt
    with pytest.raises(expected):
        _packet2c_segment_adoption_attempt(root, case)
    segment_exists = case.stage != "segment_mkdir" or case.position == "after"
    base = ("segment-checkpoints/",) if segment_exists else ()
    _assert_packet2c_exact_namespace(root, (*base, "adjoint-failure.json"))


def _packet2c_repair_coordinate_text(coordinates: G2FailureCoordinates) -> str:
    values = coordinates.model_dump()
    kind = values["coordinate_kind"]
    if kind == "singleton":
        return "singleton"
    if kind == "forward_step":
        return f"forward_step:{values['step_index']}"
    if kind == "checkpoint":
        return f"checkpoint:{values['checkpoint_ordinal']}:{values['step_index']}"
    if kind == "segment":
        return (
            f"segment:{values['segment_ordinal']}:{values['segment_left']}:"
            f"{values['segment_right']}"
        )
    if kind == "segment_endpoint":
        return (
            f"segment_endpoint:{values['segment_ordinal']}:{values['segment_left']}:"
            f"{values['segment_right']}:{values['endpoint']}:"
            f"{values['checkpoint_ordinal']}:{values['step_index']}"
        )
    if kind == "regeneration_step":
        return (
            f"regeneration:{values['segment_ordinal']}:{values['segment_left']}:"
            f"{values['segment_right']}:{values['step_index']}:"
            f"{values['regeneration_ordinal']}"
        )
    if kind == "reverse_step":
        return (
            f"reverse:{values['segment_ordinal']}:{values['segment_left']}:"
            f"{values['segment_right']}:{values['step_index']}:{values['reverse_ordinal']}"
        )
    if kind == "segment_release":
        return (
            f"segment_release:{values['segment_ordinal']}:{values['segment_left']}:"
            f"{values['segment_right']}:{values['released_step_index']}:"
            f"{values['release_ordinal']}"
        )
    raise AssertionError("unknown repair coordinate kind")


@pytest.mark.parametrize(
    "point_ordinal",
    tuple(range(274)),
    ids=lambda point_ordinal: f"point-{point_ordinal:03d}",
)
def test_packet2c_repair_r6_successful_point_matrix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    point_ordinal: int,
) -> None:
    observed: list[str] = []

    def observe(
        point: G2FailurePoint,
        position: Literal["before", "after"],
        real_operation: str,
    ) -> None:
        values = point.model_dump()
        observed.append(
            "|".join(
                (
                    values["point_kind"],
                    values["phase"],
                    values["substage"],
                    _packet2c_repair_coordinate_text(point.coordinates),
                    position,
                    real_operation,
                )
            )
        )

    monkeypatch.setattr(evaluator, "_failure_point_barrier", observe)
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(
            context,
            _packet2c_adjoint_request(tmp_path / f"points-{point_ordinal:03d}"),
        )

    expected: list[str] = []

    def add(
        point_kind: str,
        phase: str,
        stage: str,
        coordinates: str,
        real_operation: str,
    ) -> None:
        for position in ("before", "after"):
            expected.append(
                "|".join((point_kind, phase, stage, coordinates, position, real_operation))
            )

    setup = (
        ("integrator_construction", "_CountingIntegrator"),
        ("operator_construction", "_CountingSpectralOperators"),
        ("registry_configuration", "_registry_configuration"),
        ("registry_entry", "context.backing_registry+_LiveBackingRegistry.__enter__"),
    )
    for stage, operation in setup:
        add("setup", "scratch_preflight", stage, "singleton", operation)
    singleton_groups = (
        (
            "initial_validation",
            (
                ("accepted_state_projection", "operators.project+_canonical_field"),
                ("accepted_state_registration", "registry.register_array"),
                ("accepted_state_structure", "_require_structure"),
                ("accepted_initial_digest", "_field_digest"),
                ("initial_enstrophy_validation", "_direct_enstrophy+target_check"),
            ),
        ),
        (
            "terminal_validation",
            (
                ("terminal_state_structure", "_require_structure"),
                ("terminal_state_digest", "_field_digest"),
                ("objective_record_construction", "_objective_record"),
                ("terminal_covector_construction", "_terminal_covector"),
                ("terminal_covector_registration", "registry.register_array"),
                ("terminal_covector_digest", "_field_digest"),
                ("terminal_covector_snapshot", "freeze_optimizer_fourier_field"),
                ("terminal_covector_output_registration", "registry.register_output"),
                ("accepted_state_release", "registry.release"),
            ),
        ),
        (
            "manifest_endpoint_validation",
            (
                ("manifest_construction", "G2CheckpointManifest.model_construction"),
                ("manifest_reread_validation", "_require_manifest_file"),
                ("checkpoint_inventory_validation", "_require_checkpoint_inventory"),
                ("checkpoint_registry_validation", "_checkpoint_registry_barrier"),
                ("comparison_buffer_construction", "_ComparisonBuffer"),
                ("comparison_registration", "registry.register_comparison"),
                ("accepted_replay_projection", "operators.project+_canonical_field"),
                ("accepted_replay_registration", "registry.register_array"),
                ("accepted_replay_digest_validation", "_field_digest+byte_equality"),
                ("accepted_replay_release", "registry.release"),
                (
                    "final_segment_history_empty_validation",
                    "registry.require_no_segment_history",
                ),
            ),
        ),
        (
            "result_durability",
            (
                ("initial_covector_structure", "_require_structure"),
                ("initial_covector_digest", "_field_digest"),
                ("initial_covector_snapshot", "freeze_optimizer_fourier_field"),
                ("initial_covector_output_registration", "registry.register_output"),
                ("terminal_snapshot_allocation", "np.empty"),
                ("terminal_reload_registration", "registry.register_array"),
                ("terminal_snapshot_freeze", "freeze_optimizer_fourier_field"),
                ("terminal_output_registration", "registry.register_output"),
                ("terminal_physical_overlap", "registry.require_terminal_physical_overlap"),
                ("terminal_reload_release", "registry.release"),
                ("operation_trace_finalize", "trace.result"),
                ("storage_evidence", "registry.storage_evidence"),
                ("accepted_payload_construction", "_accepted_payload"),
                ("accepted_payload_digest", "canonical_payload_sha256"),
                (
                    "precleanup_record_construction",
                    "G2PrecleanupAdjointRecord.model_construction+canonical_json",
                ),
                ("precleanup_reread_validation", "adapter.read_small+strict_model_equality"),
            ),
        ),
    )
    for phase, stages in singleton_groups:
        for stage, operation in stages:
            add("computation", phase, stage, "singleton", operation)
    add(
        "computation",
        "initial_validation",
        "step_zero_metadata",
        "checkpoint:0:0",
        "_checkpoint_metadata",
    )
    add(
        "computation",
        "initial_validation",
        "step_zero_raw_registration",
        "checkpoint:0:0",
        "registry.register_raw_checkpoint",
    )
    for step in (1, 2, 3, 4):
        coordinate = f"forward_step:{step}"
        add(
            "computation",
            "forward_step_write",
            "forward_integrator_step",
            coordinate,
            "integrator.step+_canonical_field",
        )
        add(
            "computation",
            "forward_step_write",
            "forward_state_registration_replace",
            coordinate,
            "registry.replace_array",
        )
    for ordinal, step in ((1, 2), (2, 4)):
        coordinate = f"checkpoint:{ordinal}:{step}"
        add(
            "computation",
            "forward_step_write",
            "forward_checkpoint_metadata",
            coordinate,
            "_checkpoint_metadata",
        )
        add(
            "computation",
            "forward_step_write",
            "forward_raw_registration",
            coordinate,
            "registry.register_raw_checkpoint",
        )
    add(
        "computation",
        "manifest_endpoint_validation",
        "checkpoint_zero_comparison",
        "checkpoint:0:0",
        "adapter.compare_registered_checkpoint+digest_equality",
    )
    for segment_ordinal, left, right in ((1, 2, 4), (0, 0, 2)):
        segment = f"segment:{segment_ordinal}:{left}:{right}"
        for stage, operation in (
            ("segment_history_empty_validation", "registry.require_no_segment_history"),
            ("segment_manifest_validation", "_require_manifest_file"),
            ("post_segment_inventory_validation", "_require_checkpoint_inventory"),
        ):
            add("computation", "manifest_endpoint_validation", stage, segment, operation)
        left_endpoint = (
            f"segment_endpoint:{segment_ordinal}:{left}:{right}:left:{segment_ordinal}:{left}"
        )
        for stage, operation in (
            ("checkpoint_load_allocation", "np.empty"),
            ("checkpoint_load_registration", "registry.register_array"),
            (
                "checkpoint_left_read_validation",
                "adapter.read_registered_checkpoint+digest_equality",
            ),
        ):
            add(
                "computation",
                "manifest_endpoint_validation",
                stage,
                left_endpoint,
                operation,
            )
        add(
            "computation",
            "manifest_endpoint_validation",
            "checkpoint_right_comparison_validation",
            f"segment_endpoint:{segment_ordinal}:{left}:{right}:right:"
            f"{segment_ordinal + 1}:{right}",
            "adapter.compare_registered_checkpoint+digest_equality",
        )
        for step in range(left, right):
            regeneration = f"regeneration:{segment_ordinal}:{left}:{right}:{step}:{step - left}"
            add(
                "computation",
                "segment_regeneration",
                "regenerated_integrator_step",
                regeneration,
                "integrator.step+_canonical_field",
            )
            add(
                "computation",
                "segment_regeneration",
                "regenerated_state_registration",
                regeneration,
                "registry.register_array",
            )
        for step in range(right - 1, left - 1, -1):
            reverse = f"reverse:{segment_ordinal}:{left}:{right}:{step}:{right - 1 - step}"
            for stage, operation in (
                ("incoming_covector_digest", "_field_digest"),
                ("adjoint_integrator_step", "integrator.step_with_adjoint"),
                ("recomputed_endpoint_canonicalization", "_canonical_field"),
                ("recomputed_endpoint_byte_equality", "memoryview_byte_equality"),
                ("initial_covector_canonicalization", "_canonical_field"),
                ("covector_registration_replace", "registry.replace_array"),
                ("reverse_digest_record", "G2ReverseStepDigest.model_construction"),
            ):
                add("computation", "adjoint_step", stage, reverse, operation)
        for release_ordinal, released_step in enumerate(range(left, right + 1)):
            add(
                "computation",
                "adjoint_step",
                "segment_token_release",
                f"segment_release:{segment_ordinal}:{left}:{right}:"
                f"{released_step}:{release_ordinal}",
                "registry.release",
            )
    add(
        "computation",
        "result_durability",
        "terminal_checkpoint_read_validation",
        "checkpoint:2:4",
        "adapter.read_registered_checkpoint+digest_equality",
    )
    for ordinal, step in ((0, 0), (1, 2), (2, 4)):
        add(
            "finalization",
            "cleanup",
            "raw_token_release",
            f"checkpoint:{ordinal}:{step}",
            "registry.release",
        )
    for stage, operation in (
        ("comparison_token_release", "registry.release"),
        ("covector_token_release", "registry.release"),
        ("pending_output_construction", "_PendingAdjointOutputs"),
        ("output_transfer_prepare", "registry.prepare_output_transfers"),
        ("terminal_state_transfer", "registry.transfer_output"),
        ("terminal_covector_transfer", "registry.transfer_output"),
        ("initial_covector_transfer", "registry.transfer_output"),
        ("output_transfer_completion", "registry.require_transfers_complete_and_empty"),
        ("registry_exit", "_LiveBackingRegistry.__exit__"),
        (
            "envelope_construction",
            "G2AcceptedAdjointEnvelope.model_construction+canonical_json",
        ),
        ("accepted_write_confirmation", "accepted_writer_completion"),
        ("precleanup_removal_confirmation", "precleanup_unlink_completion"),
        ("accepted_fsync_confirmation", "final_root_fsync_completion"),
        ("final_inventory_confirmation", "_confirm_final_inventory"),
        ("accepted_reread_confirmation", "_confirm_accepted_reread"),
        ("pathname_revalidation_confirmation", "_confirm_pathname_revalidation"),
        ("result_components_capture", "result_components_tuple"),
    ):
        add("finalization", "cleanup", stage, "singleton", operation)
    assert len(observed) == len(set(observed)) == 274
    assert sorted(observed) == sorted(expected)
    assert observed[point_ordinal] in expected
    digest = sha256(("\n".join(sorted(observed)) + "\n").encode("ascii")).hexdigest()
    assert digest == "ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10"


def test_packet2c_repair_r3_independent_retained_artifact_oracle(tmp_path: Path) -> None:
    root = tmp_path / "retained-oracle"
    request = _packet2c_adjoint_request(root)
    assert sha256(request.optimized_initial_field.to_bytes()).hexdigest() == (
        "5cd499fd0a3c9b53cc400ad4c7f4908e34b9973feffbad5c95827c8f70a85687"
    )
    observed: list[tuple[str, int, str]] = []
    original = evaluator._checkpoint_registry_barrier

    def inspect(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
        registry: evaluator._LiveBackingRegistry,
    ) -> None:
        assert sha256(schedule.model_dump_json().encode("utf-8")).hexdigest() == (
            "e1016384496a399c02ec9917f3de4888536f56a8cbbe218d83a05b4b42b8d0c1"
        )
        snapshot = anchor.snapshot()
        assert tuple(item.spelling for item in snapshot) == (
            "segment-checkpoints/",
            "segment-checkpoints/checkpoint-manifest.json",
            "segment-checkpoints/state-00000000.c16",
            "segment-checkpoints/state-00000002.c16",
            "segment-checkpoints/state-00000004.c16",
        )
        expected_raw = (
            (
                "segment-checkpoints/state-00000000.c16",
                "6598a05221e1a8226541711a068ca75a89b3ba9836eab05a2807a864be1e05e6",
            ),
            (
                "segment-checkpoints/state-00000002.c16",
                "f80f09f98090845407b3792e07b565bf92577fc22244a4a1dddde375ea01fa38",
            ),
            (
                "segment-checkpoints/state-00000004.c16",
                "008ef6ce01246f571f80f2874ae0b79608770d201d0b1099d92eebb589a67fd3",
            ),
        )
        raw_artifacts = tuple(item for item in snapshot if item.spelling.endswith(".c16"))
        observed.extend(
            (item.spelling, cast(int, item.byte_length), cast(str, item.sha256))
            for item in raw_artifacts
        )
        assert tuple((path, digest) for path, _, digest in observed) == expected_raw
        assert all(length == 10_368 for _, length, _ in observed)
        original(adapter, schedule, registry)

    evaluator._checkpoint_registry_barrier = inspect
    try:
        with _P2CRetainedAnchor(root) as anchor:
            with G2OptimizerEvaluatorContext() as context:
                result = evaluate_checkpointed_adjoint(context, request)
            final_snapshot = anchor.snapshot()
    finally:
        evaluator._checkpoint_registry_barrier = original
    assert request.trajectory_context.digest == (
        "bf9599ce04db6b912e8b865ba7920ad3c89bf273cecd0774ba921e2185abd0ab"
    )
    assert result.checkpoint_manifest.digest == (
        "3d44e33eb44270f44b8538e827686c62d04b009377f65839c01b0ee59d46836f"
    )
    assert len(observed) == 3
    assert tuple(item.spelling for item in final_snapshot) == ("adjoint-result.json",)


_P2C_R3_MUTANTS = (
    "r3_path_oracle_reopen",
    "r3_production_oracle_reuse",
    "r3_raw_same_length_corruption",
    "r3_raw_same_size_substitution",
    "r3_optimized_accepted_digest_conflated",
)


@pytest.mark.parametrize("mutant_id", _P2C_R3_MUTANTS, ids=_P2C_R3_MUTANTS)
def test_packet2c_repair_mutant_r3_descriptor_oracle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    positive_root = tmp_path / f"{mutant_id}-positive"
    with _P2CRetainedAnchor(positive_root) as positive_anchor:
        with G2OptimizerEvaluatorContext() as positive_context:
            positive = evaluate_checkpointed_adjoint(
                positive_context,
                _packet2c_adjoint_request(positive_root),
            )
        assert tuple(item.spelling for item in positive_anchor.snapshot()) == (
            "adjoint-result.json",
        )
    assert positive.accepted_envelope.lifecycle == "accepted"

    root = tmp_path / mutant_id
    request = _packet2c_adjoint_request(root)
    original = evaluator._checkpoint_registry_barrier
    mutation_hits = 0
    observed_digest: str | None = None

    def install_mutation(
        adapter: evaluator._ScratchAdapter,
        schedule: G2CheckpointSchedule,
        registry: evaluator._LiveBackingRegistry,
    ) -> None:
        nonlocal mutation_hits, observed_digest
        mutation_hits += 1
        if mutant_id == "r3_path_oracle_reopen":
            reopened_fd = os.open(
                root / "segment-checkpoints" / "state-00000000.c16",
                os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
            )
            try:
                observed_digest = sha256(os.read(reopened_fd, 10_368)).hexdigest()
            finally:
                os.close(reopened_fd)
            original(adapter, schedule, registry)
            return
        if mutant_id == "r3_production_oracle_reuse":
            observed = audit_g2_scratch(
                G2ScratchAuditRequest(request_kind="scratch_audit", root=root)
            )
            assert isinstance(observed, G2ScratchAuditInvalid)
            original(adapter, schedule, registry)
            return

        segment_fd = os.open(
            "segment-checkpoints",
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=adapter.root_fd,
        )
        file_fd = os.open(
            "state-00000000.c16",
            os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=segment_fd,
        )
        try:
            chunks: list[bytes] = []
            remaining = 10_368
            while remaining:
                chunk = os.read(file_fd, min(remaining, 4096))
                assert chunk
                chunks.append(chunk)
                remaining -= len(chunk)
            assert os.read(file_fd, 1) == b""
            captured = b"".join(chunks)
            if mutant_id == "r3_raw_same_length_corruption":
                replacement = bytes((captured[0] ^ 1,)) + captured[1:]
            elif mutant_id == "r3_raw_same_size_substitution":
                midpoint = len(captured) // 2
                replacement = captured[midpoint:] + captured[:midpoint]
            else:
                assert mutant_id == "r3_optimized_accepted_digest_conflated"
                replacement = request.optimized_initial_field.to_bytes()
            assert len(replacement) == len(captured) == 10_368
            assert sha256(replacement).hexdigest() != sha256(captured).hexdigest()
            assert os.pwrite(file_fd, replacement, 0) == len(replacement)
            os.fsync(file_fd)
        finally:
            os.close(file_fd)
            os.close(segment_fd)
        original(adapter, schedule, registry)

    monkeypatch.setattr(evaluator, "_checkpoint_registry_barrier", install_mutation)
    expected_digest = "6598a05221e1a8226541711a068ca75a89b3ba9836eab05a2807a864be1e05e6"
    with _P2CRetainedAnchor(root) as anchor:
        if mutant_id in ("r3_path_oracle_reopen", "r3_production_oracle_reuse"):
            with G2OptimizerEvaluatorContext() as context:
                result = evaluate_checkpointed_adjoint(context, request)
            assert result.accepted_envelope.lifecycle == "accepted"
            assert tuple(item.spelling for item in anchor.snapshot()) == ("adjoint-result.json",)
        else:
            with G2OptimizerEvaluatorContext() as context:
                with pytest.raises(ValueError, match="checkpoint endpoint changed raw bytes"):
                    evaluate_checkpointed_adjoint(context, request)
            raw = next(
                item
                for item in anchor.snapshot()
                if item.spelling == "segment-checkpoints/state-00000000.c16"
            )
            assert raw.sha256 != expected_digest
    assert mutation_hits == 1
    if mutant_id == "r3_path_oracle_reopen":
        assert observed_digest == expected_digest


def test_packet2c_repair_r10_governed_duplicate_inventory() -> None:
    source = inspect.getsource(evaluator)
    method = inspect.getsource(evaluator._DescriptorRegistry.duplicate_owned)
    assert source.count("os.dup(") == 1
    assert method.count("os.dup(") == 1
    assert 'os.open("."' not in source
    assert "fcntl.F_DUPFD" not in source
    assert "os.fsync(adapter.root_fd)" not in source


_P2C_R10_MUTANTS = (
    "r10_dup_outside_registry",
    "r10_dup_role_check_removed",
    "r10_duplicate_call_added",
    "r10_borrow_source",
    "r10_reopen_dot",
    "r10_unowned_close_generalized",
    "r10_source_closed",
    "r10_fsync_seam_restored",
    "r10_semantic_alias_removed",
)


@pytest.mark.parametrize("mutant_id", _P2C_R10_MUTANTS, ids=_P2C_R10_MUTANTS)
def test_packet2c_repair_mutant_r10_static_and_dup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    positive_root_fd = os.open(
        tmp_path,
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
    )
    positive_registry = evaluator._DescriptorRegistry()
    positive_registry.adopt("scratch_root", positive_root_fd)
    positive_duplicate = positive_registry.duplicate_owned(positive_root_fd)
    assert positive_duplicate != positive_root_fd
    assert os.fstat(positive_duplicate).st_ino == os.fstat(positive_root_fd).st_ino
    assert positive_registry.close(positive_duplicate) is None
    assert os.fstat(positive_root_fd).st_mode
    assert positive_registry.close(positive_root_fd) is None

    if mutant_id == "r10_dup_outside_registry":
        source_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        duplicate_fd = os.dup(source_fd)
        registry = evaluator._DescriptorRegistry()
        assert isinstance(registry.close(duplicate_fd), RuntimeError)
        assert os.fstat(duplicate_fd).st_mode
        os.close(duplicate_fd)
        os.close(source_fd)
        return
    if mutant_id == "r10_dup_role_check_removed":
        registry = evaluator._DescriptorRegistry()
        foreign_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        registry.adopt("payload_file", foreign_fd)
        with pytest.raises(ValueError, match="retained scratch directory"):
            registry.duplicate_owned(foreign_fd)
        hostile_fd = os.dup(foreign_fd)
        registry.adopt("operation_parent", hostile_fd)
        assert any(role == "operation_parent" for role, _, _ in registry._owned)
        assert registry.close(hostile_fd) is None
        assert os.fstat(foreign_fd).st_mode
        assert registry.close(foreign_fd) is None
        return
    if mutant_id == "r10_duplicate_call_added":
        original_dup = os.dup
        duplicate_calls = 0
        surplus: list[int] = []

        def duplicate_twice(source_fd: int) -> int:
            nonlocal duplicate_calls
            duplicate_calls += 2
            first = original_dup(source_fd)
            surplus.append(original_dup(source_fd))
            return first

        monkeypatch.setattr(os, "dup", duplicate_twice)
        root_fd = os.open(
            tmp_path,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        registry = evaluator._DescriptorRegistry()
        registry.adopt("scratch_root", root_fd)
        duplicate_fd = registry.duplicate_owned(root_fd)
        assert duplicate_calls == 2
        assert registry.close(duplicate_fd) is None
        assert registry.close(root_fd) is None
        os.close(surplus.pop())
        return
    if mutant_id in ("r10_borrow_source", "r10_source_closed"):
        directory_fd = os.open(
            tmp_path,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        registry = evaluator._DescriptorRegistry()
        registry.adopt("scratch_root", directory_fd)
        if mutant_id == "r10_borrow_source":
            duplicate_fd = directory_fd
            assert duplicate_fd == directory_fd
            assert registry.close(directory_fd) is None
        else:
            duplicate_fd = registry.duplicate_owned(directory_fd)
            os.close(directory_fd)
            with pytest.raises(OSError):
                os.fstat(directory_fd)
            assert registry.close(duplicate_fd) is None
        return
    if mutant_id == "r10_reopen_dot":
        directory_fd = os.open(
            tmp_path,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        registry = evaluator._DescriptorRegistry()
        registry.adopt("scratch_root", directory_fd)
        reopened_fd = os.open(
            ".",
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
            dir_fd=directory_fd,
        )
        registry.adopt("operation_parent", reopened_fd)
        assert os.fstat(reopened_fd).st_ino == os.fstat(directory_fd).st_ino
        assert registry.close(reopened_fd) is None
        assert registry.close(directory_fd) is None
        return
    if mutant_id == "r10_unowned_close_generalized":
        foreign_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        registry = evaluator._DescriptorRegistry()
        failure = registry.close(foreign_fd)
        assert isinstance(failure, RuntimeError)
        assert os.fstat(foreign_fd).st_mode
        os.close(foreign_fd)
        hostile_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        os.close(hostile_fd)
        with pytest.raises(OSError):
            os.fstat(hostile_fd)
        return
    if mutant_id == "r10_fsync_seam_restored":
        directory_fd = os.open(
            tmp_path,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        registry = evaluator._DescriptorRegistry()
        registry.adopt("scratch_root", directory_fd)
        duplicate_fd = registry.duplicate_owned(directory_fd)
        os.fsync(directory_fd)
        assert os.fstat(duplicate_fd).st_ino == os.fstat(directory_fd).st_ino
        assert registry.close(duplicate_fd) is None
        assert registry.close(directory_fd) is None
        return
    assert mutant_id == "r10_semantic_alias_removed"
    semantic_adapter = TypeAdapter(persistence_types.G2CheckpointOrdinal)
    with pytest.raises(ValidationError):
        semantic_adapter.validate_python(-1)
    primitive_adapter = TypeAdapter(int)
    assert primitive_adapter.validate_python(-1) == -1


_P2C_R9_MUTANTS = (
    "r9_return_field",
    "r9_return_envelope",
    "r9_return_capability",
    "r9_accept_context",
    "r9_disk_authority",
    "r9_root_creating_adapter",
    "r9_repair_debris",
    "r9_model_copy_bypass",
    "r9_model_construct_bypass",
)


@pytest.mark.parametrize("mutant_id", _P2C_R9_MUTANTS, ids=_P2C_R9_MUTANTS)
def test_packet2c_repair_mutant_r9_audit_to_geometry(
    tmp_path: Path,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    if mutant_id == "r9_root_creating_adapter":
        assert not _packet2c_root_exists(root)
        audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
        assert isinstance(audit, G2ScratchAuditInvalid)
        assert not _packet2c_root_exists(root)
        return
    if mutant_id == "r9_repair_debris":
        root.mkdir(mode=0o700)
        debris = root / "unknown.tmp"
        debris.write_bytes(b"forensic debris")
        before = next(
            item for item in _packet2c_observe_now(root) if item.spelling == "unknown.tmp"
        )
        audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
        assert isinstance(audit, G2ScratchAuditInvalid)
        after = next(item for item in _packet2c_observe_now(root) if item.spelling == "unknown.tmp")
        assert after == before
        return

    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(audit, G2ScratchAuditAccepted)
    forbidden = {
        "r9_return_field": "terminal_state",
        "r9_return_envelope": "accepted_envelope",
        "r9_return_capability": "capability",
        "r9_accept_context": "trajectory_context",
        "r9_disk_authority": "receipt",
    }
    if mutant_id in forbidden:
        assert forbidden[mutant_id] not in type(audit).model_fields
    hostile = (
        audit.model_copy()
        if mutant_id == "r9_model_copy_bypass"
        else type(audit).model_construct(**audit.model_dump())
        if mutant_id == "r9_model_construct_bypass"
        else audit
    )
    payload = {
        "request_kind": "optimizer_fixed_enstrophy_geometry",
        "adjoint_result": hostile,
        "metric": G2ProductionH1Metric(metric_kind="h1", length_scale=1.0),
        "structure_tolerance": 1.0e-12,
    }
    with pytest.raises(ValidationError):
        G2OptimizerFixedEnstrophyGeometryRequest.model_validate(payload, strict=True)
    constructed = G2OptimizerFixedEnstrophyGeometryRequest.model_construct(
        request_kind="optimizer_fixed_enstrophy_geometry",
        adjoint_result=cast(G2ObjectiveAdjointResult, hostile),
        metric=G2ProductionH1Metric(metric_kind="h1", length_scale=1.0),
        structure_tolerance=1.0e-12,
    )
    with G2OptimizerEvaluatorContext() as geometry_context:
        with pytest.raises((AttributeError, TypeError, ValueError, ValidationError)):
            evaluate_optimizer_fixed_enstrophy_geometry(geometry_context, constructed)
    assert result.accepted_file_sha256 == audit.accepted_file_sha256


_P2C_R7_MUTANTS = (
    "r7_descriptor_leak",
    "r7_close_foreign_to_balance",
    "r7_fake_close",
    "r7_double_close",
    "r7_primary_masked",
)


@pytest.mark.parametrize("mutant_id", _P2C_R7_MUTANTS, ids=_P2C_R7_MUTANTS)
def test_packet2c_repair_mutant_r7_descriptor_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    registry = evaluator._DescriptorRegistry()
    owned_fd = os.open(
        tmp_path,
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
    )
    registry.adopt("scratch_root", owned_fd)
    if mutant_id == "r7_close_foreign_to_balance":
        foreign_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        assert isinstance(registry.close(foreign_fd), RuntimeError)
        assert os.fstat(foreign_fd).st_mode
        os.close(foreign_fd)
        assert registry.close(owned_fd) is None
        return
    if mutant_id == "r7_double_close":
        assert registry.close(owned_fd) is None
        assert isinstance(registry.close(owned_fd), RuntimeError)
        with pytest.raises(OSError):
            os.fstat(owned_fd)
        return
    if mutant_id == "r7_primary_masked":
        primary = ValueError("primary descriptor operation")

        def fail_close(file_fd: int) -> None:
            del file_fd
            raise OSError("secondary descriptor close")

        monkeypatch.setattr(os, "close", fail_close)
        returned = registry.close(owned_fd, primary)
        assert returned is primary
        assert any("secondary descriptor close" in note for note in primary.__notes__)
        monkeypatch.undo()
        os.close(owned_fd)
        return

    original_close = os.close

    def leave_open(file_fd: int) -> None:
        del file_fd

    monkeypatch.setattr(os, "close", leave_open)
    failure = registry.close(owned_fd)
    assert isinstance(failure, RuntimeError)
    assert "remains live" in str(failure)
    monkeypatch.undo()
    assert os.fstat(owned_fd).st_mode
    original_close(owned_fd)


_P2C_R1_MUTANTS = (
    "r1_generic_raw",
    "r1_wrong_model_path",
    "r1_noncanonical_json",
    "r1_invalid_json",
    "r1_unknown_path",
    "r1_copied_field",
    "r1_full_field_bytes",
    "r1_unregistered_alias",
    "r1_stale_token",
    "r1_released_token",
    "r1_foreign_registry",
    "r1_wrong_state_token",
    "r1_wrong_raw_path",
)


@pytest.mark.parametrize("mutant_id", _P2C_R1_MUTANTS, ids=_P2C_R1_MUTANTS)
def test_packet2c_repair_mutant_r1_public_adjoint_writer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    attempted = False
    original_small = evaluator._ScratchAdapter.write_atomic
    original_raw = evaluator._ScratchAdapter.write_registered_checkpoint

    def mutate_small(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        content: BinaryContent,
    ) -> None:
        nonlocal attempted
        if not attempted:
            attempted = True
            if mutant_id == "r1_generic_raw":
                with pytest.raises(ValueError, match="requires live registry authority"):
                    original_small(
                        adapter,
                        "segment-checkpoints/state-00000000.c16",
                        b"raw",
                    )
            elif mutant_id == "r1_wrong_model_path":
                with pytest.raises(ValidationError):
                    original_small(adapter, "adjoint-result.json", content)
            elif mutant_id == "r1_noncanonical_json":
                with pytest.raises(ValueError, match="canonical"):
                    original_small(adapter, relative, content + b" ")
            elif mutant_id == "r1_invalid_json":
                with pytest.raises(ValidationError):
                    original_small(adapter, relative, b"{")
            else:
                assert mutant_id == "r1_unknown_path"
                with pytest.raises(ValueError, match="no registered role"):
                    original_small(adapter, "unknown.json", b"{}")
        original_small(adapter, relative, content)

    def mutate_raw(
        adapter: evaluator._ScratchAdapter,
        relative: ArtifactPath,
        field: FourierVelocityField,
        authority: evaluator._CheckpointWriteAuthority,
    ) -> None:
        nonlocal attempted
        if not attempted:
            attempted = True
            registry = authority._registry
            if mutant_id == "r1_copied_field":
                copied = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
                with pytest.raises(ValueError, match="parent backing"):
                    original_raw(adapter, relative, copied, authority)
            elif mutant_id == "r1_full_field_bytes":
                with pytest.raises(ValueError, match="requires live registry authority"):
                    original_small(adapter, relative, field.tobytes(order="C"))
            elif mutant_id == "r1_unregistered_alias":
                with pytest.raises(ValueError, match="live full-span registry alias"):
                    adapter._write_atomic_view(
                        relative,
                        memoryview(field).cast("B"),
                        "raw",
                    )
            elif mutant_id in ("r1_stale_token", "r1_released_token"):
                hostile = evaluator._CheckpointWriteAuthority(
                    registry,
                    evaluator._BackingToken(),
                    authority._state_token,
                    relative,
                )
                with pytest.raises(ValueError, match="stale or foreign"):
                    original_raw(adapter, relative, field, hostile)
            elif mutant_id == "r1_foreign_registry":
                foreign = evaluator._LiveBackingRegistry(
                    registry.configuration,
                    registry._context,
                    registry._call,
                )
                foreign.__enter__()
                copied = np.array(field, dtype=np.dtype("<c16"), order="C", copy=True)
                foreign_state = foreign.register_array("accepted_state", copied)
                foreign_raw = foreign.register_raw_checkpoint(relative)
                hostile = evaluator._CheckpointWriteAuthority(
                    foreign,
                    foreign_raw,
                    foreign_state,
                    relative,
                )
                with pytest.raises(ValueError, match="parent backing"):
                    original_raw(adapter, relative, field, hostile)
                foreign.release(foreign_raw)
                foreign.release(foreign_state)
                foreign._active = False
            elif mutant_id == "r1_wrong_state_token":
                hostile = evaluator._CheckpointWriteAuthority(
                    registry,
                    authority._raw_token,
                    authority._raw_token,
                    relative,
                )
                with pytest.raises(ValueError, match="semantic role"):
                    original_raw(adapter, relative, field, hostile)
            else:
                assert mutant_id == "r1_wrong_raw_path"
                hostile = evaluator._CheckpointWriteAuthority(
                    registry,
                    authority._raw_token,
                    authority._state_token,
                    "segment-checkpoints/state-99999999.c16",
                )
                with pytest.raises(ValueError, match="path differs"):
                    original_raw(adapter, relative, field, hostile)
        original_raw(adapter, relative, field, authority)

    if mutant_id in _P2C_R1_MUTANTS[:5]:
        monkeypatch.setattr(evaluator._ScratchAdapter, "write_atomic", mutate_small)
    else:
        monkeypatch.setattr(
            evaluator._ScratchAdapter,
            "write_registered_checkpoint",
            mutate_raw,
        )
    with G2OptimizerEvaluatorContext() as context:
        result = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert attempted
    assert result.accepted_envelope.lifecycle == "accepted"


_P2C_R4_MUTANTS = (
    "r4_direct_adapter",
    "r4_integrator_early",
    "r4_call_not_consumed",
    "r4_receipt_issued",
    "r4_capability_issued",
    "r4_failure_record_written",
    "r4_absent_empty_conflated",
    "r4_debris_retry",
)


@pytest.mark.parametrize("mutant_id", _P2C_R4_MUTANTS, ids=_P2C_R4_MUTANTS)
def test_packet2c_repair_mutant_r4_public_qualification(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    match mutant_id:
        case "r4_absent_empty_conflated" | "r4_debris_retry":
            preexisting_root = True
        case _:
            preexisting_root = False
    if preexisting_root:
        positive_root = tmp_path / f"{mutant_id}-positive"
        with G2OptimizerEvaluatorContext() as positive_context:
            positive_result = evaluate_checkpointed_adjoint(
                positive_context,
                _packet2c_adjoint_request(positive_root),
            )
        assert positive_result.accepted_envelope.lifecycle == "accepted"
        root.mkdir(mode=0o700)
        debris = root / "debris.bin"
        if mutant_id == "r4_debris_retry":
            debris.write_bytes(b"retained debris")
        before = _packet2c_snapshot_tree(root)
        with G2OptimizerEvaluatorContext() as context:
            with pytest.raises(FileExistsError):
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
            assert context.ledger().checkpointed_adjoint_call == 1
            assert context._pending_receipt is None
            assert context._pending_capability is None
        assert _packet2c_snapshot_tree(root) == before
        return

    qualification_case = _P2CQualificationCase(
        stage="requested_parent_fsync",
        position="before",
        failure_kind="oserror",
    )
    with pytest.raises(OSError, match="Packet2C qualification fault"):
        _packet2c_qualification_attempt(
            tmp_path / f"{mutant_id}-positive",
            qualification_case,
        )
    events: list[str] = []
    integrator_calls = 0
    mutation_hits = 0
    direct_adapter_active = False
    original_consume = G2OptimizerEvaluatorContext.consume
    original_enter = evaluator._ScratchAdapter.__enter__

    def observe_consume(
        context: G2OptimizerEvaluatorContext,
        call_kind: evaluator._CallKind,
    ) -> evaluator._MutableOperationTrace:
        nonlocal mutation_hits
        events.append("consume")
        trace = original_consume(context, call_kind)
        if mutant_id == "r4_call_not_consumed":
            context._checkpointed_adjoint_calls -= 1
            mutation_hits += 1
        return trace

    def observe_enter(adapter: evaluator._ScratchAdapter) -> evaluator._ScratchAdapter:
        events.append("adapter")
        return original_enter(adapter)

    def reject_integrator(*args: object, **kwargs: object) -> None:
        nonlocal integrator_calls
        del args, kwargs
        integrator_calls += 1
        raise AssertionError("qualification constructed numerical machinery")

    def fail_qualification(stage: str, position: evaluator._FaultPosition) -> None:
        nonlocal direct_adapter_active, mutation_hits
        if direct_adapter_active:
            return
        if (stage, position) == ("requested_parent_fsync", "before"):
            if mutant_id == "r4_direct_adapter":
                rogue_root = tmp_path / "direct-adapter-bypass"
                direct_adapter_active = True
                try:
                    with evaluator._ScratchAdapter(rogue_root):
                        mutation_hits += 1
                finally:
                    direct_adapter_active = False
            elif mutant_id == "r4_integrator_early":
                try:
                    evaluator._CountingIntegrator(
                        _packet2c_adjoint_request(root),
                        cast(evaluator._MutableOperationTrace, object()),
                    )
                except AssertionError:
                    mutation_hits += 1
                else:
                    raise AssertionError("premature integrator mutant was not rejected")
            elif mutant_id == "r4_receipt_issued":
                context._pending_receipt = cast(evaluator._ReceiptBinding, object())
                assert context._pending_receipt is not None
                mutation_hits += 1
            elif mutant_id == "r4_capability_issued":
                context._pending_capability = cast(evaluator._PendingCapabilityBinding, object())
                assert context._pending_capability is not None
                mutation_hits += 1
            elif mutant_id == "r4_failure_record_written":
                root.mkdir(mode=0o700)
                (root / "adjoint-failure.json").write_bytes(b'{"premature":true}')
                mutation_hits += 1
            raise OSError("qualification boundary fault")

    monkeypatch.setattr(G2OptimizerEvaluatorContext, "consume", observe_consume)
    monkeypatch.setattr(evaluator._ScratchAdapter, "__enter__", observe_enter)
    monkeypatch.setattr(evaluator._CountingIntegrator, "__init__", reject_integrator)
    monkeypatch.setattr(evaluator, "_scratch_fault_barrier", fail_qualification)
    with G2OptimizerEvaluatorContext() as context:
        with pytest.raises(OSError, match="qualification boundary fault"):
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        expected_calls = 0 if mutant_id == "r4_call_not_consumed" else 1
        assert context.ledger().checkpointed_adjoint_call == expected_calls
        assert context._pending_receipt is None
        assert context._pending_capability is None
    assert events[:2] == ["consume", "adapter"]
    assert mutation_hits == 1
    if mutant_id == "r4_integrator_early":
        assert integrator_calls == 1
    else:
        assert integrator_calls == 0
    if mutant_id == "r4_direct_adapter":
        assert _packet2c_root_exists(tmp_path / "direct-adapter-bypass")
    elif mutant_id == "r4_failure_record_written":
        assert "adjoint-failure.json" in _packet2c_inventory(root)
        assert isinstance(
            audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root)),
            G2ScratchAuditInvalid,
        )
    else:
        assert not _packet2c_root_exists(root)


_P2C_R8_MUTANTS = (
    "r8_skip_ordinal",
    "r8_duplicate_ordinal",
    "r8_spelling_ignored",
    "r8_trust_prefix",
    "r8_leaf_only",
    "r8_follow_symlink",
    "r8_lexical_redirect",
    "r8_drop_first_walk",
    "r8_drop_second_walk",
    "r8_second_walk_no_receipt",
    "r8_second_walk_receipt_not_revoked",
)


@pytest.mark.parametrize("mutant_id", _P2C_R8_MUTANTS, ids=_P2C_R8_MUTANTS)
def test_packet2c_repair_mutant_r8_public_component_race(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    if mutant_id in _P2C_R8_MUTANTS[:3]:
        parent = tmp_path / "a" / "b" / "parent"
        parent.mkdir(parents=True)
        original = evaluator._scratch_component_barrier
        mutation_hits = 0

        def run_walk(root: Path, install_mutant: bool) -> tuple[tuple[int, str], ...]:
            observed: list[tuple[int, str]] = []
            selected_ordinal = len(root.parent.parts) // 2

            def observe(
                stage: evaluator._PathWalkStage,
                component_index: int,
                component: str,
                identity: evaluator._ScratchIdentity,
            ) -> evaluator._ScratchIdentity:
                nonlocal mutation_hits
                result = original(stage, component_index, component, identity)
                if stage != "initial_parent":
                    return result
                selected = install_mutant and component_index == selected_ordinal
                if selected:
                    mutation_hits += 1
                    if mutant_id == "r8_skip_ordinal":
                        return result
                    if mutant_id == "r8_duplicate_ordinal":
                        observed.append((component_index, component))
                    else:
                        component = f"{component}-changed"
                observed.append((component_index, component))
                return result

            monkeypatch.setattr(evaluator, "_scratch_component_barrier", observe)
            with G2OptimizerEvaluatorContext() as context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
            return tuple(observed)

        positive_root = parent / "positive"
        positive = run_walk(positive_root, False)
        assert positive == tuple(enumerate(positive_root.parts))
        hostile_root = parent / "hostile"
        hostile = run_walk(hostile_root, True)
        assert mutation_hits == 1
        expected_hostile = tuple(enumerate(hostile_root.parts))
        assert hostile != expected_hostile
        with pytest.raises(AssertionError):
            assert hostile == expected_hostile
        return

    race_cases = (
        _P2CRaceCase(
            point="before_first_checkpoint_write",
            component="level_a",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_first_revalidation",
            component="level_b",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_first_checkpoint_write",
            component="requested_parent",
            attack="symlink_substitution",
        ),
        _P2CRaceCase(
            point="before_leaf_create",
            component="requested_parent",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_first_revalidation",
            component="requested_parent",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_second_revalidation",
            component="requested_parent",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_second_revalidation",
            component="scratch_leaf",
            attack="directory_replacement",
        ),
        _P2CRaceCase(
            point="before_second_revalidation",
            component="scratch_leaf",
            attack="symlink_substitution",
        ),
    )
    test_packet2c_repair_r8_race_matrix(
        tmp_path,
        race_cases[_P2C_R8_MUTANTS[3:].index(mutant_id)],
    )


_P2C_R5_MUTANTS = (
    "r5_constant_failure_point",
    "r5_accepted_without_precleanup",
    "r5_accepted_without_receipt",
    "r5_receipt_retained_after_failure",
    "r5_cleanup_continues",
    "r5_forensics_deleted",
    "r5_accepted_published_early",
    "r5_capability_retained",
)


@pytest.mark.parametrize("mutant_id", _P2C_R5_MUTANTS, ids=_P2C_R5_MUTANTS)
def test_packet2c_repair_mutant_r5_public_lifecycle(
    tmp_path: Path,
    mutant_id: str,
) -> None:
    if mutant_id == "r5_constant_failure_point":
        observed: list[tuple[str, str]] = []
        for constant_instance in ("segment_root_fsync", "final_inventory"):
            lifecycle_case = _P2CLifecycleCase(
                instance=constant_instance,
                position="before",
                failure_kind="oserror",
            )
            root = tmp_path / constant_instance
            with pytest.raises(OSError):
                _packet2c_lifecycle_attempt(root, lifecycle_case)
            failure_record: G2AdjointFailure = TypeAdapter(G2AdjointFailure).validate_json(
                _packet2c_read_now(root, "adjoint-failure.json"),
                strict=True,
            )
            assert failure_record.failure_point.point_kind == "lifecycle"
            observed.append((failure_record.phase, failure_record.failure_point.instance))
        assert observed == [
            ("initial_validation", "segment_root_fsync"),
            ("cleanup", "final_inventory"),
        ]
        return

    if mutant_id in ("r5_accepted_without_precleanup", "r5_accepted_published_early"):
        substage: _P2CWriterSubstage = (
            "parent_open" if mutant_id == "r5_accepted_without_precleanup" else "replace"
        )
        position: _P2CFaultPosition = (
            "before" if mutant_id == "r5_accepted_without_precleanup" else "after"
        )
        writer_case = _P2CWriterCase(
            role="accepted",
            substage=substage,
            position=position,
            failure_kind="oserror",
        )
        root = tmp_path / mutant_id
        with pytest.raises(OSError):
            _packet2c_writer_attempt(root, writer_case)
        _assert_packet2c_writer_namespace(root, writer_case, abrupt=False)
        inventory = _packet2c_inventory(root)
        if mutant_id == "r5_accepted_without_precleanup":
            assert "adjoint-precleanup.json" in inventory
            assert "adjoint-result.json" not in inventory
        else:
            assert "adjoint-precleanup.json" in inventory
            assert "adjoint-result.json" in inventory
        return

    lifecycle_instance: _P2CLifecycleInstance = (
        "checkpoint_unlink_first"
        if mutant_id in ("r5_cleanup_continues", "r5_forensics_deleted")
        else "capability_eligibility"
    )
    lifecycle_case = _P2CLifecycleCase(
        instance=lifecycle_instance,
        position="before",
        failure_kind="oserror",
    )
    root = tmp_path / mutant_id
    with pytest.raises(OSError):
        _packet2c_lifecycle_attempt(root, lifecycle_case)
    expected = _packet2c_lifecycle_base_inventory(lifecycle_instance, "before")
    if _packet2c_failure_record_expected(lifecycle_instance):
        expected = (*expected, "adjoint-failure.json")
    _assert_packet2c_exact_namespace(root, expected)
    if mutant_id == "r5_cleanup_continues":
        assert set(_P2C_RAW_PATHS).issubset(_packet2c_inventory(root))
    elif mutant_id == "r5_forensics_deleted":
        inventory = _packet2c_inventory(root)
        assert "adjoint-precleanup.json" in inventory
        assert "segment-checkpoints/" in inventory
    else:
        assert mutant_id in (
            "r5_accepted_without_receipt",
            "r5_receipt_retained_after_failure",
            "r5_capability_retained",
        )
        assert _packet2c_inventory(root) == ("adjoint-result.json",)


_P2C_R6_AUDIT_MUTANTS = (
    "r6_raw_digest_corruption",
    "r6_manifest_digest",
    "r6_missing_interior",
    "r6_prefix_not_suffix",
    "r6_extra_raw",
    "r6_raw_without_manifest",
    "r6_precleanup_accepted_segment",
    "r6_accepted_manifest",
    "r6_mismatched_records",
    "r6_wrong_root",
    "r6_temporary",
    "r6_symlink",
    "r6_nonregular",
    "r6_failure_phase_state_mismatch",
    "r6_freeform_substage",
    "r6_secondary_point_erased",
)


def _packet2c_retained_failure_root(root: Path) -> G2ScratchAuditFailure:
    case = _P2CLifecycleCase(
        instance="checkpoint_unlink_first",
        position="before",
        failure_kind="oserror",
    )
    with pytest.raises(OSError):
        _packet2c_lifecycle_attempt(root, case)
    audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(audit, G2ScratchAuditFailure)
    return audit


@pytest.mark.parametrize("mutant_id", _P2C_R6_AUDIT_MUTANTS, ids=_P2C_R6_AUDIT_MUTANTS)
def test_packet2c_repair_mutant_r6_audit_loader(
    tmp_path: Path,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    if mutant_id in (
        "r6_precleanup_accepted_segment",
        "r6_accepted_manifest",
        "r6_mismatched_records",
        "r6_wrong_root",
    ):
        with G2OptimizerEvaluatorContext() as context:
            accepted = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        positive = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
        assert isinstance(positive, G2ScratchAuditAccepted)
        if mutant_id == "r6_wrong_root":
            copied_root = tmp_path / "wrong-root-copy"
            copied_root.mkdir(mode=0o700)
            (copied_root / "adjoint-result.json").write_bytes(
                _packet2c_read_now(root, "adjoint-result.json")
            )
            root = copied_root
        elif mutant_id == "r6_mismatched_records":
            other_root = tmp_path / "mismatched-source"
            with G2OptimizerEvaluatorContext() as context:
                other = evaluate_checkpointed_adjoint(
                    context,
                    _packet2c_adjoint_request(other_root),
                )
            precleanup = G2PrecleanupAdjointRecord(
                lifecycle="precleanup",
                payload=other.accepted_envelope.payload,
                payload_sha256=other.accepted_envelope.payload_sha256,
            )
            (root / "adjoint-precleanup.json").write_bytes(
                precleanup.model_dump_json().encode("utf-8")
            )
        else:
            retained_root = tmp_path / "retained-source"
            _packet2c_retained_failure_root(retained_root)
            segment = root / "segment-checkpoints"
            segment.mkdir(mode=0o700)
            if mutant_id == "r6_accepted_manifest":
                (segment / "checkpoint-manifest.json").write_bytes(
                    _packet2c_read_now(
                        retained_root,
                        "segment-checkpoints/checkpoint-manifest.json",
                    )
                )
        invalid = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
        assert isinstance(invalid, G2ScratchAuditInvalid)
        assert accepted.accepted_envelope.lifecycle == "accepted"
        return

    _packet2c_retained_failure_root(root)
    segment = root / "segment-checkpoints"
    raw_zero = segment / "state-00000000.c16"
    manifest = segment / "checkpoint-manifest.json"
    failure_path = root / "adjoint-failure.json"
    if mutant_id == "r6_raw_digest_corruption":
        content = _packet2c_read_now(root, "segment-checkpoints/state-00000000.c16")
        raw_zero.write_bytes(bytes((content[0] ^ 1,)) + content[1:])
    elif mutant_id == "r6_manifest_digest":
        content = _packet2c_read_now(root, "segment-checkpoints/checkpoint-manifest.json")
        manifest.write_bytes(bytes((content[0] ^ 1,)) + content[1:])
    elif mutant_id == "r6_missing_interior":
        (segment / "state-00000002.c16").unlink()
    elif mutant_id == "r6_prefix_not_suffix":
        (segment / "state-00000004.c16").unlink()
    elif mutant_id == "r6_extra_raw":
        (segment / "state-99999999.c16").write_bytes(
            _packet2c_read_now(root, "segment-checkpoints/state-00000000.c16")
        )
    elif mutant_id == "r6_raw_without_manifest":
        manifest.unlink()
    elif mutant_id == "r6_temporary":
        (segment / ".state.tmp").write_bytes(b"temporary")
    elif mutant_id == "r6_symlink":
        (segment / "linked-state").symlink_to(raw_zero)
    elif mutant_id == "r6_nonregular":
        os.mkfifo(segment / "state.fifo")
    else:
        failure_bytes = _packet2c_read_now(root, "adjoint-failure.json")
        if mutant_id == "r6_failure_phase_state_mismatch":
            failure_bytes = failure_bytes.replace(
                b'"phase":"cleanup"',
                b'"phase":"initial_validation"',
                1,
            )
        elif mutant_id == "r6_freeform_substage":
            failure_bytes = failure_bytes.replace(
                b'"instance":"checkpoint_unlink_first"',
                b'"instance":"freeform"',
                1,
            )
        else:
            assert mutant_id == "r6_secondary_point_erased"
            failure_bytes = failure_bytes.replace(
                b'"secondary_failures":',
                b'"secondary_failures_erased":',
                1,
            )
        failure_path.write_bytes(failure_bytes)
    invalid = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(invalid, G2ScratchAuditInvalid)


_P2C_R6_POINT_MUTANTS = (
    "r6_accepted_initial_digest_omitted",
    "r6_computation_point_collapsed",
    "r6_coordinate_omitted",
    "r6_coordinate_swapped",
    "r6_coordinate_extra",
    "r6_segment_release_coordinate_reused",
    "r6_failure_record_coordinate_substituted",
    "r6_checkpoint_zero_substituted",
    "r6_checkpoint_terminal_substituted",
    "r6_checkpoint_first_interior_swapped",
    "r6_checkpoint_last_interior_swapped",
    "r6_checkpoint_endpoint_swapped",
    "r6_raw_writer_phase_swapped",
    "r6_final_history_stage_omitted",
    "r6_segment_history_stage_collapsed",
    "r6_successful_point_omitted",
    "r6_successful_point_duplicated",
    "r6_successful_point_relabeled",
    "r6_successful_point_coordinate_substituted",
    "r6_successful_point_operation_unobserved",
    "r6_checkpoint_registry_noop",
    "r6_result_components_label_only",
    "r6_operator_attribute_falsepass",
    "r6_registry_enter_factory_omitted",
    "r6_operator_outer_primary",
    "r6_final_inventory_owner_swapped",
    "r6_accepted_reread_owner_swapped",
    "r6_path_revalidation_owner_swapped",
)


@pytest.mark.parametrize("mutant_id", _P2C_R6_POINT_MUTANTS, ids=_P2C_R6_POINT_MUTANTS)
def test_packet2c_repair_mutant_r6_point_oracle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    original_registry_barrier = evaluator._checkpoint_registry_barrier
    original_capture = evaluator._capture_result_components
    original_operator_init = evaluator._CountingSpectralOperators.__init__
    original_registry_enter = evaluator._TrackedRegistryContext.__enter__
    expected_digest = "ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10"
    special_mutants = {
        "r6_checkpoint_registry_noop",
        "r6_result_components_label_only",
        "r6_operator_attribute_falsepass",
        "r6_registry_enter_factory_omitted",
    }

    def run_path(
        root: Path,
        install_mutant: bool,
    ) -> tuple[
        tuple[str, ...],
        tuple[int, int, int, int],
        Sha256Digest | None,
        int,
        str | None,
    ]:
        observed: list[str] = []
        registry_barriers = 0
        result_captures = 0
        operator_constructions = 0
        registry_entries = 0
        mutation_hits = 0
        emission_ordinal = 0

        def observe_point(
            point: G2FailurePoint,
            position: evaluator._FaultPosition,
            real_operation: str,
        ) -> None:
            nonlocal emission_ordinal, mutation_hits
            if not isinstance(
                point,
                (G2SetupFailurePoint, G2ComputationFailurePoint, G2FinalizationFailurePoint),
            ):
                raise AssertionError("successful point oracle observed a non-operation point")
            key = "|".join(
                (
                    point.point_kind,
                    point.phase,
                    point.substage,
                    _packet2c_repair_coordinate_text(point.coordinates),
                    position,
                    real_operation,
                )
            )
            selected = (
                install_mutant
                and mutant_id not in special_mutants
                and emission_ordinal == sum(mutant_id.encode("ascii")) % 274
            )
            emission_ordinal += 1
            if not selected:
                observed.append(key)
                return
            mutation_hits += 1
            if mutant_id.endswith("_omitted"):
                return
            if mutant_id == "r6_successful_point_duplicated":
                observed.extend((key, key))
                return
            parts = key.split("|")
            if mutant_id.endswith("_collapsed"):
                parts[0] = "setup" if parts[0] != "setup" else "finalization"
            elif "coordinate" in mutant_id or "checkpoint" in mutant_id:
                parts[3] = "singleton" if parts[3] != "singleton" else "checkpoint:0:0"
            elif mutant_id == "r6_successful_point_operation_unobserved":
                parts.pop()
            elif "owner_swapped" in mutant_id or mutant_id == "r6_operator_outer_primary":
                parts[0] = "setup" if parts[0] != "setup" else "finalization"
            else:
                parts[2] = f"mutated_{parts[2]}"
            observed.append("|".join(parts))

        def observe_registry_barrier(
            adapter: evaluator._ScratchAdapter,
            schedule: G2CheckpointSchedule,
            registry: evaluator._LiveBackingRegistry,
        ) -> None:
            nonlocal registry_barriers, mutation_hits
            if install_mutant and mutant_id == "r6_checkpoint_registry_noop":
                mutation_hits += 1
                return
            registry_barriers += 1
            original_registry_barrier(adapter, schedule, registry)

        def observe_capture(
            retained: tuple[
                G2ObjectiveEvaluationRecord,
                G2CheckpointManifest,
                G2PerCallOperationTrace,
                G2StorageEvidence,
                tuple[G2ReverseStepDigest, ...],
            ],
            envelope: G2AcceptedAdjointEnvelope,
            envelope_bytes: bytes,
        ) -> tuple[
            G2ObjectiveEvaluationRecord,
            G2CheckpointManifest,
            G2PerCallOperationTrace,
            G2StorageEvidence,
            tuple[G2ReverseStepDigest, ...],
            G2AcceptedAdjointEnvelope,
            Sha256Digest,
        ]:
            nonlocal result_captures, mutation_hits
            result_captures += 1
            captured = original_capture(retained, envelope, envelope_bytes)
            if install_mutant and mutant_id == "r6_result_components_label_only":
                mutation_hits += 1
                digest = captured[-1]
                changed = ("0" if digest[0] != "0" else "1") + digest[1:]
                return (*captured[:-1], changed)
            return captured

        def observe_operator_init(
            operators: evaluator._CountingSpectralOperators,
            config: FixedStepIntegrationConfig,
            trace: evaluator._MutableOperationTrace,
        ) -> None:
            nonlocal operator_constructions, mutation_hits
            if install_mutant and mutant_id == "r6_operator_attribute_falsepass":
                mutation_hits += 1
                raise RuntimeError("operator construction omitted")
            operator_constructions += 1
            original_operator_init(operators, config, trace)

        def observe_registry_enter(
            tracked: evaluator._TrackedRegistryContext,
        ) -> evaluator._LiveBackingRegistry:
            nonlocal registry_entries, mutation_hits
            if install_mutant and mutant_id == "r6_registry_enter_factory_omitted":
                mutation_hits += 1
                raise RuntimeError("registry entry factory omitted")
            registry_entries += 1
            return original_registry_enter(tracked)

        monkeypatch.setattr(evaluator, "_failure_point_barrier", observe_point)
        monkeypatch.setattr(evaluator, "_checkpoint_registry_barrier", observe_registry_barrier)
        monkeypatch.setattr(evaluator, "_capture_result_components", observe_capture)
        monkeypatch.setattr(
            evaluator._CountingSpectralOperators,
            "__init__",
            observe_operator_init,
        )
        monkeypatch.setattr(
            evaluator._TrackedRegistryContext,
            "__enter__",
            observe_registry_enter,
        )
        accepted_sha: Sha256Digest | None = None
        rejection: str | None = None
        try:
            with G2OptimizerEvaluatorContext() as context:
                result = evaluate_checkpointed_adjoint(
                    context,
                    _packet2c_adjoint_request(root),
                )
            accepted_sha = result.accepted_file_sha256
        except (RuntimeError, ValidationError) as error:
            if mutant_id not in {
                "r6_result_components_label_only",
                "r6_operator_attribute_falsepass",
                "r6_registry_enter_factory_omitted",
            }:
                raise
            assert install_mutant
            rejection = str(error)
        return (
            tuple(observed),
            (registry_barriers, result_captures, operator_constructions, registry_entries),
            accepted_sha,
            mutation_hits,
            rejection,
        )

    positive_keys, positive_counts, positive_sha, positive_hits, positive_rejection = run_path(
        tmp_path / f"{mutant_id}-positive",
        False,
    )
    assert positive_hits == 0
    assert positive_rejection is None
    assert positive_counts == (1, 1, 1, 1)
    _packet2c_require_frozen_keyset(positive_keys, 274, expected_digest)
    assert (
        positive_sha
        == sha256(
            _packet2c_read_now(tmp_path / f"{mutant_id}-positive", "adjoint-result.json")
        ).hexdigest()
    )

    hostile_root = tmp_path / f"{mutant_id}-hostile"
    hostile_keys, hostile_counts, hostile_sha, hostile_hits, rejection = run_path(
        hostile_root,
        True,
    )
    assert hostile_hits == 1
    if mutant_id == "r6_checkpoint_registry_noop":
        assert hostile_counts[0] == 0
    elif mutant_id == "r6_result_components_label_only":
        assert hostile_sha is None
        assert rejection is not None and "accepted adjoint file digest changed" in rejection
    elif mutant_id == "r6_operator_attribute_falsepass":
        assert hostile_counts[2] == 0 and hostile_sha is None
        assert rejection == "operator construction omitted"
    elif mutant_id == "r6_registry_enter_factory_omitted":
        assert hostile_counts[3] == 0 and hostile_sha is None
        assert rejection == "registry entry factory omitted"
    else:
        with pytest.raises(AssertionError):
            _packet2c_require_frozen_keyset(hostile_keys, 274, expected_digest)


_P2C_R6_STRUCTURED_NOTE_MUTANTS = (
    "r6_failure_forensics_snapshot_untracked",
    "r6_failure_model_construction_untracked",
    "r6_failure_serialization_untracked",
    "r6_failure_writer_preflight_untracked",
    "r6_failure_writer_secondary_erased",
    "r6_failure_writer_secondary_promoted",
    "r6_failure_record_descriptor_primary_collapsed",
)


def _packet2c_failure_record_note(error: BaseException) -> G2FailureRecordWriteFailure:
    prefix = "failure_record_write_failure:"
    notes = tuple(note for note in error.__notes__ if note.startswith(prefix))
    assert len(notes) == 1
    return TypeAdapter(G2FailureRecordWriteFailure).validate_json(
        notes[0].removeprefix(prefix),
        strict=True,
    )


def _packet2c_inject_initial_validation_primary(
    point: G2FailurePoint,
    position: evaluator._FaultPosition,
    real_operation: str,
) -> None:
    del real_operation
    if (
        isinstance(point, G2ComputationFailurePoint)
        and point.substage == "accepted_state_structure"
        and position == "before"
    ):
        raise ValueError("Packet2C structured-note primary")


@pytest.mark.parametrize(
    "mutant_id",
    _P2C_R6_STRUCTURED_NOTE_MUTANTS,
    ids=_P2C_R6_STRUCTURED_NOTE_MUTANTS,
)
def test_packet2c_repair_mutant_r6_structured_failure_note(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    primary_injected = False

    def inject_primary(
        point: G2FailurePoint,
        position: evaluator._FaultPosition,
        real_operation: str,
    ) -> None:
        nonlocal primary_injected
        if (
            isinstance(point, G2ComputationFailurePoint)
            and point.substage == "accepted_state_structure"
            and position == "before"
        ):
            primary_injected = True
        _packet2c_inject_initial_validation_primary(point, position, real_operation)

    monkeypatch.setattr(
        evaluator,
        "_failure_point_barrier",
        inject_primary,
    )
    preparation_by_mutant: dict[str, _P2CFailureRecordPreparationStage] = {
        "r6_failure_forensics_snapshot_untracked": "forensics_snapshot",
        "r6_failure_model_construction_untracked": "failure_model_construction",
        "r6_failure_serialization_untracked": "canonical_serialization",
        "r6_failure_writer_preflight_untracked": "strict_writer_preflight",
    }
    reached = 0

    if mutant_id in preparation_by_mutant:
        selected_stage = preparation_by_mutant[mutant_id]

        def fail_preparation(
            substage: _P2CFailureRecordPreparationStage,
            position: evaluator._FaultPosition,
        ) -> None:
            nonlocal reached
            if (substage, position) == (selected_stage, "before"):
                reached += 1
                raise OSError(f"Packet2C {selected_stage} failure")

        monkeypatch.setattr(evaluator, "_failure_record_preparation_barrier", fail_preparation)
    elif mutant_id in (
        "r6_failure_writer_secondary_erased",
        "r6_failure_writer_secondary_promoted",
    ):
        prerequisite_reached = False

        def fail_writer_with_cleanup(
            role: evaluator._WriterRole,
            substage: evaluator._WriterSubstage,
            position: evaluator._FaultPosition,
            file_fd: evaluator._FileDescriptor | None,
        ) -> None:
            nonlocal prerequisite_reached, reached
            del file_fd
            if (role, substage, position) == ("failure_record", "file_fsync", "after"):
                prerequisite_reached = True
                raise OSError("packet2c cleanup prerequisite")
            if prerequisite_reached and (role, substage, position) == (
                "failure_record",
                "cleanup_unlink",
                "before",
            ):
                reached += 1
                raise OSError("Packet2C failure-record cleanup secondary")

        monkeypatch.setattr(evaluator, "_atomic_writer_barrier", fail_writer_with_cleanup)
    else:
        assert mutant_id == "r6_failure_record_descriptor_primary_collapsed"

        def fail_descriptor_close(
            role: evaluator._DescriptorRole,
            file_fd: evaluator._FileDescriptor,
            position: evaluator._FaultPosition,
        ) -> None:
            nonlocal reached
            del file_fd
            if primary_injected and (role, position) == ("payload_file", "before"):
                reached += 1
                raise OSError("Packet2C failure-record descriptor close")

        monkeypatch.setattr(evaluator, "_descriptor_close_barrier", fail_descriptor_close)

    with pytest.raises(ValueError, match="structured-note primary") as caught:
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert reached == 1
    note = _packet2c_failure_record_note(caught.value)
    if mutant_id in preparation_by_mutant:
        assert isinstance(note, G2FailureRecordPreparationWriteFailure)
        assert note.substage == preparation_by_mutant[mutant_id]
        assert note.position == "before"
        assert note.primary_origin == "stage_operation"
        assert note.secondary_failures == ()
        assert "adjoint-failure.json" not in _packet2c_inventory(root)
        return
    assert isinstance(note, G2FailureRecordAtomicWriteFailure)
    if mutant_id == "r6_failure_record_descriptor_primary_collapsed":
        assert note.primary_origin == "resource_cleanup"
        assert note.substage == "file_close"
        assert note.secondary_failures == ()
        retained: G2AdjointFailure = TypeAdapter(G2AdjointFailure).validate_json(
            _packet2c_read_now(root, "adjoint-failure.json"),
            strict=True,
        )
        assert retained.failure_point.point_kind == "computation"
        return
    assert note.primary_origin == "writer_stage"
    assert note.substage == "file_fsync"
    assert note.position == "after"
    assert len(note.secondary_failures) == 1
    secondary = note.secondary_failures[0]
    assert secondary.secondary_kind == "atomic_cleanup"
    assert secondary.substage == "cleanup_unlink"
    payload = note.model_dump()
    if mutant_id == "r6_failure_writer_secondary_erased":
        payload["secondary_failures"] = ()
        erased = G2FailureRecordAtomicWriteFailure.model_validate(payload, strict=True)
        assert erased != note
    else:
        payload["substage"] = "cleanup_unlink"
        with pytest.raises(ValidationError):
            G2FailureRecordAtomicWriteFailure.model_validate(payload, strict=True)


_P2C_R6_ALIAS_MUTANTS = (
    "r6_alias_cleanup_erased",
    "r6_dual_alias_cleanup_reordered",
)


@pytest.mark.parametrize("mutant_id", _P2C_R6_ALIAS_MUTANTS, ids=_P2C_R6_ALIAS_MUTANTS)
def test_packet2c_repair_mutant_r6_structured_alias_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    selected_roles = (
        ("checkpoint_write_slice",)
        if mutant_id == "r6_alias_cleanup_erased"
        else ("checkpoint_write_slice", "checkpoint_write_full")
    )
    injected_roles: list[str] = []

    def fail_alias_release(
        role: evaluator._AliasRole,
        release_point: _P2CAliasReleasePoint,
        token: evaluator._AliasToken,
    ) -> None:
        del token
        if (
            release_point == "release_barrier_before"
            and role in selected_roles
            and role not in injected_roles
        ):
            injected_roles.append(role)
            raise OSError(f"Packet2C {role} cleanup failure")

    monkeypatch.setattr(evaluator, "_alias_release_barrier", fail_alias_release)
    with pytest.raises(OSError, match="checkpoint_write_slice cleanup failure"):
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert tuple(injected_roles) == selected_roles
    record: G2AdjointFailure = TypeAdapter(G2AdjointFailure).validate_json(
        _packet2c_read_now(root, "adjoint-failure.json"),
        strict=True,
    )
    assert isinstance(record.failure_point, G2ResourceCleanupFailurePoint)
    assert record.failure_point.origin.cleanup_kind == "alias_release"
    assert record.failure_point.origin.alias_role == "checkpoint_write_slice"
    if mutant_id == "r6_alias_cleanup_erased":
        mutated = record.model_dump()
        mutated["failure_point"] = record.failure_point.enclosing.model_dump()
        with pytest.raises(ValidationError):
            TypeAdapter(G2AdjointFailure).validate_python(mutated, strict=True)
        return
    assert len(record.secondary_failures) == 1
    secondary = record.secondary_failures[0]
    assert secondary.secondary_kind == "live_alias"
    assert secondary.origin.alias_role == "checkpoint_write_full"
    assert record.failure_point.origin.release_ordinal < secondary.origin.release_ordinal
    reordered = record.model_dump()
    reordered["secondary_failures"] = ()
    assert reordered != record.model_dump()


_P2C_R6_RESOURCE_MUTANTS = (
    "r6_primary_alias_cleanup_omitted",
    "r6_primary_descriptor_cleanup_omitted",
    "r6_cleanup_enclosing_point_promoted",
    "r6_alias_full_slice_swapped",
    "r6_alias_role_swapped",
    "r6_alias_occurrence_swapped",
    "r6_alias_span_corrupted",
    "r6_cleanup_order_reversed",
    "r6_preparation_secondary_erased",
    "r6_preparation_secondary_promoted",
    "r6_descriptor_occurrence_swapped",
    "r6_descriptor_identity_corrupted",
    "r6_resource_enclosure_alternate",
)


def _packet2c_alias_cleanup_failure(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    dual: bool,
) -> G2AdjointFailure:
    selected_roles = (
        ("checkpoint_write_slice", "checkpoint_write_full") if dual else ("checkpoint_write_slice",)
    )
    injected_roles: list[str] = []

    def fail_alias_release(
        role: evaluator._AliasRole,
        release_point: _P2CAliasReleasePoint,
        token: evaluator._AliasToken,
    ) -> None:
        del token
        if (
            release_point == "release_barrier_before"
            and role in selected_roles
            and role not in injected_roles
        ):
            injected_roles.append(role)
            raise OSError(f"Packet2C {role} resource cleanup")

    monkeypatch.setattr(evaluator, "_alias_release_barrier", fail_alias_release)
    with pytest.raises(OSError, match="checkpoint_write_slice resource cleanup"):
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert tuple(injected_roles) == selected_roles
    return TypeAdapter(G2AdjointFailure).validate_json(
        _packet2c_read_now(root, "adjoint-failure.json"),
        strict=True,
    )


def _packet2c_descriptor_cleanup_failure(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> G2AdjointFailure:
    descriptor_fault_armed = False
    descriptor_failures = 0

    def observe_evaluation(
        point: G2FailurePoint,
        position: evaluator._FaultPosition,
        real_operation: str,
    ) -> None:
        nonlocal descriptor_fault_armed
        del real_operation
        if (
            isinstance(point, G2ComputationFailurePoint)
            and point.substage == "checkpoint_zero_comparison"
            and position == "before"
        ):
            descriptor_fault_armed = True

    def fail_descriptor(
        role: evaluator._DescriptorRole,
        file_fd: evaluator._FileDescriptor,
        position: evaluator._FaultPosition,
    ) -> None:
        nonlocal descriptor_failures
        del file_fd
        if descriptor_fault_armed and (role, position) == ("payload_file", "before"):
            descriptor_failures += 1
            if descriptor_failures == 1:
                raise OSError("Packet2C descriptor resource cleanup")

    monkeypatch.setattr(evaluator, "_failure_point_barrier", observe_evaluation)
    monkeypatch.setattr(evaluator, "_descriptor_close_barrier", fail_descriptor)
    with pytest.raises(OSError, match="descriptor resource cleanup"):
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert descriptor_failures >= 1
    return TypeAdapter(G2AdjointFailure).validate_json(
        _packet2c_read_now(root, "adjoint-failure.json"),
        strict=True,
    )


def _packet2c_preparation_secondary_failure(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> G2FailureRecordPreparationWriteFailure:
    primary_injected = False
    read_failed = False
    descriptor_failed = False
    original_read = os.read

    def inject_primary(
        point: G2FailurePoint,
        position: evaluator._FaultPosition,
        real_operation: str,
    ) -> None:
        nonlocal primary_injected
        del real_operation
        if (
            isinstance(point, G2ComputationFailurePoint)
            and point.substage == "terminal_state_structure"
            and position == "before"
        ):
            primary_injected = True
            raise ValueError("Packet2C preparation-secondary outer primary")

    def fail_forensic_read(file_fd: int, byte_count: int) -> bytes:
        nonlocal read_failed
        if primary_injected and not read_failed:
            read_failed = True
            raise OSError("Packet2C forensic read primary")
        return original_read(file_fd, byte_count)

    def fail_post_close(
        role: evaluator._DescriptorRole,
        file_fd: evaluator._FileDescriptor,
        position: evaluator._FaultPosition,
    ) -> None:
        nonlocal descriptor_failed
        del file_fd
        if (
            read_failed
            and not descriptor_failed
            and (role, position)
            == (
                "payload_file",
                "after",
            )
        ):
            descriptor_failed = True
            raise OSError("Packet2C forensic descriptor secondary")

    monkeypatch.setattr(evaluator, "_failure_point_barrier", inject_primary)
    monkeypatch.setattr(os, "read", fail_forensic_read)
    monkeypatch.setattr(evaluator, "_descriptor_close_barrier", fail_post_close)
    with pytest.raises(ValueError, match="outer primary") as caught:
        with G2OptimizerEvaluatorContext() as context:
            evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
    assert read_failed and descriptor_failed
    note = _packet2c_failure_record_note(caught.value)
    assert isinstance(note, G2FailureRecordPreparationWriteFailure)
    assert note.substage == "forensics_snapshot"
    assert note.position == "during"
    assert len(note.secondary_failures) == 1
    assert note.secondary_failures[0].secondary_kind == "descriptor_close"
    return note


@pytest.mark.parametrize(
    "mutant_id",
    _P2C_R6_RESOURCE_MUTANTS,
    ids=_P2C_R6_RESOURCE_MUTANTS,
)
def test_packet2c_repair_mutant_r6_structured_resource_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    root = tmp_path / mutant_id
    if mutant_id.startswith("r6_preparation_secondary_"):
        note = _packet2c_preparation_secondary_failure(root, monkeypatch)
        payload = note.model_dump()
        if mutant_id.endswith("erased"):
            payload["secondary_failures"] = ()
            erased = G2FailureRecordPreparationWriteFailure.model_validate(
                payload,
                strict=True,
            )
            assert erased != note
        else:
            payload["primary_origin"] = "resource_cleanup"
            promoted = G2FailureRecordPreparationWriteFailure.model_validate(
                payload,
                strict=True,
            )
            assert promoted != note
        return

    descriptor_mutants = (
        "r6_primary_descriptor_cleanup_omitted",
        "r6_descriptor_occurrence_swapped",
        "r6_descriptor_identity_corrupted",
    )
    record = (
        _packet2c_descriptor_cleanup_failure(root, monkeypatch)
        if mutant_id in descriptor_mutants
        else _packet2c_alias_cleanup_failure(
            root,
            monkeypatch,
            mutant_id == "r6_cleanup_order_reversed",
        )
    )
    assert isinstance(record.failure_point, G2ResourceCleanupFailurePoint)
    original = record.model_dump()
    mutated = record.model_dump()
    failure_point = cast(dict[str, object], mutated["failure_point"])
    origin = cast(dict[str, object], failure_point["origin"])
    enclosure = cast(dict[str, object], failure_point["enclosing"])
    if mutant_id in (
        "r6_primary_alias_cleanup_omitted",
        "r6_primary_descriptor_cleanup_omitted",
    ):
        mutated["failure_point"] = enclosure
    elif mutant_id == "r6_cleanup_enclosing_point_promoted":
        failure_point["point_kind"] = enclosure["enclosing_kind"]
    elif mutant_id == "r6_alias_full_slice_swapped":
        origin["alias_role"] = "checkpoint_write_full"
    elif mutant_id == "r6_alias_role_swapped":
        origin["alias_role"] = "checkpoint_read_slice"
    elif mutant_id == "r6_alias_occurrence_swapped":
        origin["release_ordinal"] = int(cast(int, origin["release_ordinal"])) + 1
    elif mutant_id == "r6_alias_span_corrupted":
        span = cast(dict[str, object], origin["span"])
        span["byte_offset"] = int(cast(int, span["byte_offset"])) + 1
    elif mutant_id == "r6_cleanup_order_reversed":
        secondaries = cast(list[object], mutated["secondary_failures"])
        assert len(secondaries) == 1
        mutated["secondary_failures"] = list(reversed((secondaries[0], origin)))
    elif mutant_id == "r6_descriptor_occurrence_swapped":
        origin["close_ordinal"] = int(cast(int, origin["close_ordinal"])) + 1
    elif mutant_id == "r6_descriptor_identity_corrupted":
        origin["inode"] = int(cast(int, origin["inode"])) + 1
    else:
        assert mutant_id == "r6_resource_enclosure_alternate"
        enclosure.clear()
        enclosure.update({"enclosing_kind": "setup", "substage": "registry_entry"})
    assert mutated != original
    if mutant_id in (
        "r6_primary_alias_cleanup_omitted",
        "r6_primary_descriptor_cleanup_omitted",
        "r6_cleanup_enclosing_point_promoted",
        "r6_alias_full_slice_swapped",
        "r6_alias_role_swapped",
        "r6_cleanup_order_reversed",
    ):
        with pytest.raises(ValidationError):
            TypeAdapter(G2AdjointFailure).validate_python(mutated, strict=True)


class _P2CObservedBinaryStream:
    def __init__(
        self,
        stream: BinaryIO,
        events: list[str],
        label: str,
        mutant_id: str | None,
        mutation_hits: list[str],
    ) -> None:
        self._stream = stream
        self._events = events
        self._label = label
        self._mutant_id = mutant_id
        self._mutation_hits = mutation_hits

    def __enter__(self) -> Self:
        self._stream.__enter__()
        return self

    def flush(self) -> None:
        if self._mutant_id == "r2_flush_omitted" and not self._mutation_hits:
            self._mutation_hits.append(self._mutant_id)
            return
        if self._mutant_id == "r2_flush_reordered" and not self._mutation_hits:
            self._mutation_hits.append(self._mutant_id)
            os.fsync(self._stream.fileno())
        self._events.append(f"flush|{self._label}")
        self._stream.flush()
        if self._mutant_id == "r2_flush_duplicated" and not self._mutation_hits:
            self._mutation_hits.append(self._mutant_id)
            self._stream.flush()
            self._events.append(f"flush|{self._label}")

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None:
        return self._stream.__exit__(exc_type, exc, traceback)


def _packet2c_real_atomic_operation_log(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
    cleanup_failure: bool,
    mutant_id: str | None = None,
) -> tuple[str, ...]:
    events: list[str] = []
    active_atomic = "atomic:none"
    active_scratch = "scratch:none"
    cleanup_prerequisite = False
    mutation_hits: list[str] = []
    directory_fds: list[int] = []
    payload_fd: int | None = None
    original_open = os.open
    original_write = os.write
    original_fdopen = os.fdopen
    original_fsync = os.fsync
    original_replace = os.replace
    original_unlink = os.unlink
    original_close = os.close

    def descriptor_identity(file_fd: int) -> str:
        observed = os.fstat(file_fd)
        return f"{file_fd}:{observed.st_dev}:{observed.st_ino}"

    def observe_atomic(
        role: evaluator._WriterRole,
        substage: evaluator._WriterSubstage,
        position: evaluator._FaultPosition,
        file_fd: evaluator._FileDescriptor | None,
    ) -> None:
        nonlocal active_atomic, cleanup_prerequisite
        active_atomic = f"atomic:{role}:{substage}:{position}"
        events.append(f"barrier|{active_atomic}")
        prerequisite_position = (
            "before" if mutant_id == "r2_cleanup_prerequisite_drift" else "after"
        )
        if (
            cleanup_failure
            and not cleanup_prerequisite
            and (role, substage, position) == ("raw", "file_fsync", prerequisite_position)
        ):
            cleanup_prerequisite = True
            if mutant_id == "r2_cleanup_prerequisite_drift":
                mutation_hits.append(mutant_id)
            raise OSError("packet2c cleanup prerequisite")
        if (
            cleanup_prerequisite
            and mutant_id
            in (
                "r2_primary_masked",
                "r2_writer_cleanup_mispromoted",
                "r2_cleanup_exit_structured_evidence_fabricated",
            )
            and (role, substage, position) == ("raw", "cleanup_unlink", "before")
        ):
            raise OSError("Packet2C selected cleanup secondary")

    def observe_scratch(stage: str, position: evaluator._FaultPosition) -> None:
        nonlocal active_scratch
        active_scratch = f"scratch:{stage}:{position}"
        events.append(f"barrier|{active_scratch}")

    def observed_open(
        path: str | bytes | os.PathLike[str] | os.PathLike[bytes],
        flags: int,
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> int:
        nonlocal payload_fd
        if (
            mutant_id == "r2_o_excl_removed"
            and not mutation_hits
            and active_atomic == "atomic:raw:temporary_open:before"
        ):
            flags &= ~os.O_EXCL
            mutation_hits.append(mutant_id)
        opened = original_open(path, flags, mode, dir_fd=dir_fd)
        if stat.S_ISDIR(os.fstat(opened).st_mode):
            directory_fds.append(opened)
        elif active_atomic == "atomic:raw:temporary_open:before":
            payload_fd = opened
        events.append(
            f"open|{active_scratch}|{active_atomic}|flags={flags}|fd={descriptor_identity(opened)}"
        )
        return opened

    def observed_write(file_fd: int, content: bytes | memoryview) -> int:
        if (
            mutant_id in ("r2_labels_without_call", "r2_zero_write_progress")
            and not mutation_hits
            and active_atomic == "atomic:raw:write_first:before"
        ):
            mutation_hits.append(mutant_id)
            return 0 if mutant_id == "r2_zero_write_progress" else len(content)
        count = original_write(file_fd, content)
        events.append(f"write|{active_atomic}|fd={descriptor_identity(file_fd)}|count={count}")
        return count

    def observed_fdopen(
        file_fd: int,
        mode: str,
        buffering: int = -1,
        closefd: bool = True,
    ) -> _P2CObservedBinaryStream:
        assert not closefd
        events.append(f"fdopen|{active_atomic}|fd={descriptor_identity(file_fd)}|closefd=False")
        stream = cast(BinaryIO, original_fdopen(file_fd, mode, buffering, closefd=closefd))
        return _P2CObservedBinaryStream(
            stream,
            events,
            active_atomic,
            mutant_id,
            mutation_hits,
        )

    def observed_fsync(file_fd: int) -> None:
        omission_labels = {
            "r2_requested_parent_fsync_omitted": "scratch:requested_parent_fsync:before",
            "r2_requested_root_parent_fsync_omitted": (
                "scratch:requested_root_parent_fsync:before"
            ),
            "r2_qualification_root_fsync_omitted": "scratch:qualification_root_fsync:before",
            "r2_qualification_file_fsync_omitted": ("scratch:qualification_file_fsync:before"),
            "r2_qualification_directory_fsync_omitted": (
                "scratch:qualification_directory_fsync:before"
            ),
            "r2_qualification_final_root_fsync_omitted": (
                "scratch:qualification_final_root_fsync:before"
            ),
            "r2_writer_file_fsync_omitted": "atomic:raw:file_fsync:before",
            "r2_writer_parent_fsync_omitted": "atomic:raw:parent_fsync:before",
            "r2_writer_cleanup_fsync_omitted": "atomic:raw:cleanup_fsync:before",
            "r2_segment_root_fsync_omitted": "scratch:segment_root_fsync:before",
            "r2_segment_cleanup_fsync_omitted": "scratch:segment_cleanup_fsync:before",
            "r2_segment_removal_root_fsync_omitted": ("scratch:segment_removal_root_fsync:before"),
            "r2_final_root_fsync_omitted": "scratch:final_root_fsync:before",
        }
        target = omission_labels.get(mutant_id or "")
        if target is not None and not mutation_hits and target in (active_scratch, active_atomic):
            mutation_hits.append(cast(str, mutant_id))
            return
        if (
            mutant_id in ("r2_fsync_wrong_descriptor", "r2_fsync_reordered")
            and not mutation_hits
            and active_atomic == "atomic:raw:file_fsync:before"
        ):
            wrong_fd = next(candidate for candidate in directory_fds if candidate != file_fd)
            original_fsync(wrong_fd)
            wrong_label = (
                active_atomic
                if mutant_id == "r2_fsync_wrong_descriptor"
                else "atomic:raw:parent_fsync:before"
            )
            events.append(
                f"fsync|{active_scratch}|{wrong_label}|fd={descriptor_identity(wrong_fd)}"
            )
            mutation_hits.append(mutant_id)
        original_fsync(file_fd)
        events.append(f"fsync|{active_scratch}|{active_atomic}|fd={descriptor_identity(file_fd)}")

    def observed_replace(
        source: str | bytes,
        destination: str | bytes,
        *,
        src_dir_fd: int | None = None,
        dst_dir_fd: int | None = None,
    ) -> None:
        assert src_dir_fd is not None and dst_dir_fd is not None
        if (
            mutant_id == "r2_close_before_replace"
            and not mutation_hits
            and active_atomic == "atomic:raw:replace:before"
        ):
            assert payload_fd is not None
            original_close(payload_fd)
            events.append(f"close|{active_scratch}|{active_atomic}|fd=payload-before-replace")
            mutation_hits.append(mutant_id)
        if (
            mutant_id == "r2_cross_directory_replace"
            and not mutation_hits
            and active_atomic == "atomic:raw:replace:before"
        ):
            foreign = root.parent / f"{root.name}-foreign"
            foreign.mkdir(mode=0o700)
            foreign_fd = original_open(
                foreign,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
            )
            try:
                original_replace(
                    source,
                    destination,
                    src_dir_fd=src_dir_fd,
                    dst_dir_fd=foreign_fd,
                )
            finally:
                original_close(foreign_fd)
            mutation_hits.append(mutant_id)
            return
        events.append(
            "replace|"
            f"{active_atomic}|src={source!r}|dst={destination!r}|"
            f"src_parent={descriptor_identity(src_dir_fd)}|"
            f"dst_parent={descriptor_identity(dst_dir_fd)}"
        )
        original_replace(
            source,
            destination,
            src_dir_fd=src_dir_fd,
            dst_dir_fd=dst_dir_fd,
        )
        if (
            mutant_id == "r2_replaced_destination_deleted"
            and not mutation_hits
            and active_atomic == "atomic:raw:replace:before"
        ):
            original_unlink(destination, dir_fd=dst_dir_fd)
            mutation_hits.append(mutant_id)

    def observed_unlink(
        path: str | bytes,
        *,
        dir_fd: int | None = None,
    ) -> None:
        parent = "none" if dir_fd is None else descriptor_identity(dir_fd)
        events.append(f"unlink|{active_scratch}|{active_atomic}|path={path!r}|parent={parent}")
        original_unlink(path, dir_fd=dir_fd)

    def observed_close(file_fd: int) -> None:
        events.append(f"close|{active_scratch}|{active_atomic}|fd={descriptor_identity(file_fd)}")
        original_close(file_fd)

    monkeypatch.setattr(evaluator, "_atomic_writer_barrier", observe_atomic)
    monkeypatch.setattr(evaluator, "_scratch_fault_barrier", observe_scratch)
    monkeypatch.setattr(os, "open", observed_open)
    monkeypatch.setattr(os, "write", observed_write)
    monkeypatch.setattr(os, "fdopen", observed_fdopen)
    monkeypatch.setattr(os, "fsync", observed_fsync)
    monkeypatch.setattr(os, "replace", observed_replace)
    monkeypatch.setattr(os, "unlink", observed_unlink)
    monkeypatch.setattr(os, "close", observed_close)
    if mutant_id in (
        "r2_primary_masked",
        "r2_writer_cleanup_mispromoted",
        "r2_cleanup_exit_structured_evidence_fabricated",
    ):
        original_secondary = evaluator._append_secondary_failure

        def mutate_secondary_authority(
            primary: BaseException,
            action: str,
            secondary: BaseException,
        ) -> None:
            if "atomic temporary unlink" in action and not mutation_hits:
                mutation_hits.append(mutant_id)
                if mutant_id == "r2_primary_masked":
                    raise secondary
                if mutant_id == "r2_writer_cleanup_mispromoted":
                    raise OSError("Packet2C cleanup promoted to primary")
                primary.add_note("fabricated structured cleanup evidence")
                return
            original_secondary(primary, action, secondary)

        monkeypatch.setattr(evaluator, "_append_secondary_failure", mutate_secondary_authority)
    if cleanup_failure:
        with pytest.raises(OSError) as caught:
            with G2OptimizerEvaluatorContext() as context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        assert cleanup_prerequisite
        events.append(f"outcome|rejected|OSError|{caught.value}")
    elif mutant_id is None:
        with G2OptimizerEvaluatorContext() as context:
            result = evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        assert (
            result.accepted_file_sha256
            == sha256(_packet2c_read_now(root, "adjoint-result.json")).hexdigest()
        )
        events.append("outcome|accepted")
    else:
        try:
            with G2OptimizerEvaluatorContext() as context:
                evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))
        except BaseException as error:
            events.append(f"outcome|rejected|{type(error).__name__}|{error}")
        else:
            events.append("outcome|accepted")
    if mutant_id is not None:
        assert mutation_hits == [mutant_id]
    return tuple(events)


@pytest.fixture(scope="module")
def packet2c_atomic_operation_logs(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    root = tmp_path_factory.mktemp("packet2c-real-operation-log")
    success_patch = pytest.MonkeyPatch()
    try:
        success = _packet2c_real_atomic_operation_log(
            root / "success",
            success_patch,
            False,
        )
    finally:
        success_patch.undo()
    cleanup_patch = pytest.MonkeyPatch()
    try:
        cleanup = _packet2c_real_atomic_operation_log(
            root / "cleanup",
            cleanup_patch,
            True,
        )
    finally:
        cleanup_patch.undo()
    return success, cleanup


def _packet2c_atomic_required_markers(events: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(
        marker
        for marker in (
            "flags=",
            "write|",
            "fdopen|",
            "flush|",
            "fsync|scratch:requested_parent_fsync:before",
            "fsync|scratch:requested_root_parent_fsync:before",
            "fsync|scratch:qualification_root_fsync:before",
            "fsync|scratch:qualification_file_fsync:before",
            "fsync|scratch:qualification_directory_fsync:before",
            "fsync|scratch:qualification_final_root_fsync:before",
            "atomic:raw:file_fsync:before",
            "atomic:raw:parent_fsync:before",
            "scratch:segment_root_fsync:before",
            "scratch:segment_cleanup_fsync:before",
            "scratch:segment_removal_root_fsync:before",
            "scratch:final_root_fsync:before",
            "replace|",
            "close|",
        )
        if any(marker in event for event in events)
    )


def test_packet2c_repair_r2_real_atomic_operation_log(
    packet2c_atomic_operation_logs: tuple[tuple[str, ...], tuple[str, ...]],
) -> None:
    success, cleanup = packet2c_atomic_operation_logs
    markers = _packet2c_atomic_required_markers(success)
    assert len(markers) == 18
    assert any("atomic:raw:cleanup_fsync:before" in event for event in cleanup)
    for role in ("raw", "manifest", "precleanup", "accepted"):
        flush_index = next(
            index
            for index, event in enumerate(success)
            if event.startswith("flush|") and f"atomic:{role}:stream_flush:before" in event
        )
        file_fsync_index = next(
            index
            for index, event in enumerate(success)
            if event.startswith("fsync|") and f"atomic:{role}:file_fsync:before" in event
        )
        replace_index = next(
            index
            for index, event in enumerate(success)
            if event.startswith("replace|") and f"atomic:{role}:replace:before" in event
        )
        parent_fsync_index = next(
            index
            for index, event in enumerate(success)
            if event.startswith("fsync|") and f"atomic:{role}:parent_fsync:before" in event
        )
        assert flush_index < file_fsync_index < replace_index < parent_fsync_index


_P2C_R2_MUTANTS = (
    "r2_o_excl_removed",
    "r2_flush_omitted",
    "r2_flush_duplicated",
    "r2_flush_reordered",
    "r2_requested_parent_fsync_omitted",
    "r2_requested_root_parent_fsync_omitted",
    "r2_qualification_root_fsync_omitted",
    "r2_qualification_file_fsync_omitted",
    "r2_qualification_directory_fsync_omitted",
    "r2_qualification_final_root_fsync_omitted",
    "r2_writer_file_fsync_omitted",
    "r2_writer_parent_fsync_omitted",
    "r2_writer_cleanup_fsync_omitted",
    "r2_segment_root_fsync_omitted",
    "r2_segment_cleanup_fsync_omitted",
    "r2_segment_removal_root_fsync_omitted",
    "r2_final_root_fsync_omitted",
    "r2_fsync_reordered",
    "r2_fsync_wrong_descriptor",
    "r2_close_before_replace",
    "r2_cross_directory_replace",
    "r2_labels_without_call",
    "r2_zero_write_progress",
    "r2_replaced_destination_deleted",
    "r2_primary_masked",
    "r2_writer_cleanup_mispromoted",
    "r2_cleanup_exit_structured_evidence_fabricated",
    "r2_cleanup_prerequisite_drift",
)


def _packet2c_r2_cleanup_exit_mutant_child(
    root_text: str,
    connection: Connection,
) -> None:
    root = TypeAdapter(G2OptimizerScratchDirectory).validate_python(root_text, strict=True)
    prerequisite = False

    def exit_with_fabricated_evidence(
        role: evaluator._WriterRole,
        substage: evaluator._WriterSubstage,
        position: evaluator._FaultPosition,
        file_fd: evaluator._FileDescriptor | None,
    ) -> None:
        nonlocal prerequisite
        del file_fd
        if not prerequisite and (role, substage, position) == (
            "raw",
            "file_fsync",
            "after",
        ):
            prerequisite = True
            raise OSError("packet2c cleanup prerequisite")
        if prerequisite and (role, substage, position) == (
            "raw",
            "cleanup_unlink",
            "before",
        ):
            (root / "adjoint-failure.json").write_bytes(b'{"fabricated":true}')
            connection.send(
                _packet2c_abrupt_wire(
                    _P2CCleanupAbruptToken(
                        token_kind="cleanup",
                        cleanup_target="raw",
                        prerequisite_primary_key="raw|file_fsync|after",
                        cleanup_coordinates="raw|cleanup_unlink",
                        position="before",
                        consumed_public_call=True,
                        deletion_prefix=(),
                        secondary_failure_count=0,
                        receipt_state="absent",
                        operation_prefix=(
                            "raw:file_fsync:after",
                            "raw:cleanup_unlink:before",
                        ),
                        child_pid=os.getpid(),
                        exit_code=94,
                    )
                )
            )
            os._exit(94)

    evaluator._atomic_writer_barrier = exit_with_fabricated_evidence
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(context, _packet2c_adjoint_request(root))


@pytest.mark.parametrize("mutant_id", _P2C_R2_MUTANTS, ids=_P2C_R2_MUTANTS)
def test_packet2c_repair_mutant_r2_real_atomic_operation_log(
    packet2c_atomic_operation_logs: tuple[tuple[str, ...], tuple[str, ...]],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutant_id: str,
) -> None:
    if mutant_id == "r2_cleanup_exit_structured_evidence_fabricated":
        root = tmp_path / mutant_id
        spawn = multiprocessing.get_context("spawn")
        receive, send = spawn.Pipe(duplex=False)
        process = spawn.Process(
            target=_packet2c_r2_cleanup_exit_mutant_child,
            args=(str(root), send),
        )
        process.start()
        assert process.pid is not None
        send.close()
        assert receive.poll(20.0)
        token = _packet2c_receive_abrupt_token(receive, "cleanup", process.pid)
        assert isinstance(token, _P2CCleanupAbruptToken)
        process.join(20.0)
        assert process.exitcode == 94
        _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
        receive.close()
        process.close()
        assert _packet2c_read_now(root, "adjoint-failure.json") == b'{"fabricated":true}'
        audit = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
        assert isinstance(audit, G2ScratchAuditInvalid)
        return
    success, cleanup = packet2c_atomic_operation_logs
    cleanup_mutants = (
        "r2_writer_cleanup_fsync_omitted",
        "r2_primary_masked",
        "r2_writer_cleanup_mispromoted",
        "r2_cleanup_prerequisite_drift",
    )
    baseline = cleanup if mutant_id in cleanup_mutants else success
    mutated = _packet2c_real_atomic_operation_log(
        tmp_path / mutant_id,
        monkeypatch,
        mutant_id in cleanup_mutants,
        mutant_id,
    )
    assert mutated
    assert mutated != baseline, f"{mutant_id} did not change the real operation boundary"
    if mutant_id == "r2_flush_omitted":
        assert sum(event.startswith("flush|") for event in mutated) < sum(
            event.startswith("flush|") for event in baseline
        )
    elif mutant_id == "r2_flush_duplicated":
        assert sum(event.startswith("flush|") for event in mutated) > sum(
            event.startswith("flush|") for event in baseline
        )
    elif mutant_id == "r2_close_before_replace":
        assert any("payload-before-replace" in event for event in mutated)
    elif mutant_id in ("r2_labels_without_call", "r2_zero_write_progress"):
        assert sum(
            event.startswith("write|") and "atomic:raw:write_first:before" in event
            for event in mutated
        ) < sum(
            event.startswith("write|") and "atomic:raw:write_first:before" in event
            for event in baseline
        )
    elif mutant_id == "r2_fsync_reordered":
        parent_index = next(
            index
            for index, event in enumerate(mutated)
            if event.startswith("fsync|") and "atomic:raw:parent_fsync:before" in event
        )
        file_index = next(
            index
            for index, event in enumerate(mutated)
            if event.startswith("fsync|") and "atomic:raw:file_fsync:before" in event
        )
        assert parent_index < file_index


_P2C_LITERAL_MUTANT_ORACLE = (
    "r1_generic_raw|R1|public_adjoint_writer|canonical_role_write",
    "r1_wrong_model_path|R1|public_adjoint_writer|canonical_role_write",
    "r1_noncanonical_json|R1|public_adjoint_writer|canonical_role_write",
    "r1_invalid_json|R1|public_adjoint_writer|canonical_role_write",
    "r1_unknown_path|R1|public_adjoint_writer|canonical_role_write",
    "r1_copied_field|R1|public_adjoint_writer|canonical_role_write",
    "r1_full_field_bytes|R1|public_adjoint_writer|canonical_role_write",
    "r1_unregistered_alias|R1|public_adjoint_writer|canonical_role_write",
    "r1_stale_token|R1|public_adjoint_writer|canonical_role_write",
    "r1_released_token|R1|public_adjoint_writer|canonical_role_write",
    "r1_foreign_registry|R1|public_adjoint_writer|canonical_role_write",
    "r1_wrong_state_token|R1|public_adjoint_writer|canonical_role_write",
    "r1_wrong_raw_path|R1|public_adjoint_writer|canonical_role_write",
    "r2_o_excl_removed|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_flush_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_flush_duplicated|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_flush_reordered|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_requested_parent_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_requested_root_parent_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_qualification_root_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_qualification_file_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_qualification_directory_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_qualification_final_root_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_writer_file_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_writer_parent_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_writer_cleanup_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_segment_root_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_segment_cleanup_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_segment_removal_root_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_final_root_fsync_omitted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_fsync_reordered|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_fsync_wrong_descriptor|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_close_before_replace|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_cross_directory_replace|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_labels_without_call|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_zero_write_progress|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_replaced_destination_deleted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_primary_masked|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_writer_cleanup_mispromoted|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_cleanup_exit_structured_evidence_fabricated|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r2_cleanup_prerequisite_drift|R2|real_atomic_operation_log|unmutated_atomic_order",
    "r3_path_oracle_reopen|R3|test_descriptor_oracle|canonical_descriptor_snapshot",
    "r3_production_oracle_reuse|R3|test_descriptor_oracle|canonical_descriptor_snapshot",
    "r3_raw_same_length_corruption|R3|test_descriptor_oracle|canonical_descriptor_snapshot",
    "r3_raw_same_size_substitution|R3|test_descriptor_oracle|canonical_descriptor_snapshot",
    "r3_optimized_accepted_digest_conflated|R3|test_descriptor_oracle|canonical_descriptor_snapshot",
    "r4_direct_adapter|R4|public_qualification|qualified_failure_matrix",
    "r4_integrator_early|R4|public_qualification|qualified_failure_matrix",
    "r4_call_not_consumed|R4|public_qualification|qualified_failure_matrix",
    "r4_receipt_issued|R4|public_qualification|qualified_failure_matrix",
    "r4_capability_issued|R4|public_qualification|qualified_failure_matrix",
    "r4_failure_record_written|R4|public_qualification|qualified_failure_matrix",
    "r4_absent_empty_conflated|R4|public_qualification|qualified_failure_matrix",
    "r4_debris_retry|R4|public_qualification|qualified_failure_matrix",
    "r5_constant_failure_point|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_accepted_without_precleanup|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_accepted_without_receipt|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_receipt_retained_after_failure|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_cleanup_continues|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_forensics_deleted|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_accepted_published_early|R5|public_lifecycle|phase_valid_lifecycle",
    "r5_capability_retained|R5|public_lifecycle|phase_valid_lifecycle",
    "r6_raw_digest_corruption|R6|audit_loader|valid_state_grammar",
    "r6_manifest_digest|R6|audit_loader|valid_state_grammar",
    "r6_missing_interior|R6|audit_loader|valid_state_grammar",
    "r6_prefix_not_suffix|R6|audit_loader|valid_state_grammar",
    "r6_extra_raw|R6|audit_loader|valid_state_grammar",
    "r6_raw_without_manifest|R6|audit_loader|valid_state_grammar",
    "r6_precleanup_accepted_segment|R6|audit_loader|valid_state_grammar",
    "r6_accepted_manifest|R6|audit_loader|valid_state_grammar",
    "r6_mismatched_records|R6|audit_loader|valid_state_grammar",
    "r6_wrong_root|R6|audit_loader|valid_state_grammar",
    "r6_temporary|R6|audit_loader|valid_state_grammar",
    "r6_symlink|R6|audit_loader|valid_state_grammar",
    "r6_nonregular|R6|audit_loader|valid_state_grammar",
    "r6_failure_phase_state_mismatch|R6|audit_loader|valid_state_grammar",
    "r6_freeform_substage|R6|audit_loader|valid_state_grammar",
    "r6_secondary_point_erased|R6|audit_loader|valid_state_grammar",
    "r6_failure_forensics_snapshot_untracked|R6|public_lifecycle|structured_failure_note",
    "r6_failure_model_construction_untracked|R6|public_lifecycle|structured_failure_note",
    "r6_failure_serialization_untracked|R6|public_lifecycle|structured_failure_note",
    "r6_failure_writer_preflight_untracked|R6|public_lifecycle|structured_failure_note",
    "r6_failure_writer_secondary_erased|R6|public_lifecycle|structured_failure_note",
    "r6_failure_writer_secondary_promoted|R6|public_lifecycle|structured_failure_note",
    "r6_failure_record_descriptor_primary_collapsed|R6|public_lifecycle|structured_failure_note",
    "r6_alias_cleanup_erased|R6|public_lifecycle|structured_alias_cleanup",
    "r6_dual_alias_cleanup_reordered|R6|public_lifecycle|structured_alias_cleanup",
    "r6_accepted_initial_digest_omitted|R6|public_lifecycle|injective_failure_point",
    "r6_computation_point_collapsed|R6|public_lifecycle|injective_failure_point",
    "r6_coordinate_omitted|R6|public_lifecycle|injective_failure_point",
    "r6_coordinate_swapped|R6|public_lifecycle|injective_failure_point",
    "r6_coordinate_extra|R6|public_lifecycle|injective_failure_point",
    "r6_segment_release_coordinate_reused|R6|public_lifecycle|injective_failure_point",
    "r6_failure_record_coordinate_substituted|R6|public_lifecycle|injective_failure_point",
    "r6_primary_alias_cleanup_omitted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_primary_descriptor_cleanup_omitted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_cleanup_enclosing_point_promoted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_alias_full_slice_swapped|R6|public_lifecycle|structured_resource_cleanup",
    "r6_alias_role_swapped|R6|public_lifecycle|structured_resource_cleanup",
    "r6_alias_occurrence_swapped|R6|public_lifecycle|structured_resource_cleanup",
    "r6_alias_span_corrupted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_cleanup_order_reversed|R6|public_lifecycle|structured_resource_cleanup",
    "r6_preparation_secondary_erased|R6|public_lifecycle|structured_resource_cleanup",
    "r6_preparation_secondary_promoted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_descriptor_occurrence_swapped|R6|public_lifecycle|structured_resource_cleanup",
    "r6_descriptor_identity_corrupted|R6|public_lifecycle|structured_resource_cleanup",
    "r6_resource_enclosure_alternate|R6|public_lifecycle|structured_resource_cleanup",
    "r6_checkpoint_zero_substituted|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_checkpoint_terminal_substituted|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_checkpoint_first_interior_swapped|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_checkpoint_last_interior_swapped|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_checkpoint_endpoint_swapped|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_raw_writer_phase_swapped|R6|audit_loader|semantic_checkpoint_coordinates",
    "r6_final_history_stage_omitted|R6|public_lifecycle|exact_history_validation_points",
    "r6_segment_history_stage_collapsed|R6|public_lifecycle|exact_history_validation_points",
    "r6_successful_point_omitted|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_successful_point_duplicated|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_successful_point_relabeled|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_successful_point_coordinate_substituted|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_successful_point_operation_unobserved|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_checkpoint_registry_noop|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_result_components_label_only|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_operator_attribute_falsepass|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_registry_enter_factory_omitted|R6|public_successful_point_oracle|complete_point_multiset",
    "r6_operator_outer_primary|R6|public_lifecycle|singular_failure_owner",
    "r6_final_inventory_owner_swapped|R6|public_lifecycle|singular_failure_owner",
    "r6_accepted_reread_owner_swapped|R6|public_lifecycle|singular_failure_owner",
    "r6_path_revalidation_owner_swapped|R6|public_lifecycle|singular_failure_owner",
    "r7_descriptor_leak|R7|descriptor_cleanup|three_part_descriptor_control",
    "r7_close_foreign_to_balance|R7|descriptor_cleanup|three_part_descriptor_control",
    "r7_fake_close|R7|descriptor_cleanup|three_part_descriptor_control",
    "r7_double_close|R7|descriptor_cleanup|three_part_descriptor_control",
    "r7_primary_masked|R7|descriptor_cleanup|three_part_descriptor_control",
    "r8_skip_ordinal|R8|public_component_race|full_identity_walk",
    "r8_duplicate_ordinal|R8|public_component_race|full_identity_walk",
    "r8_spelling_ignored|R8|public_component_race|full_identity_walk",
    "r8_trust_prefix|R8|public_component_race|full_identity_walk",
    "r8_leaf_only|R8|public_component_race|full_identity_walk",
    "r8_follow_symlink|R8|public_component_race|full_identity_walk",
    "r8_lexical_redirect|R8|public_component_race|full_identity_walk",
    "r8_drop_first_walk|R8|public_component_race|full_identity_walk",
    "r8_drop_second_walk|R8|public_component_race|full_identity_walk",
    "r8_second_walk_no_receipt|R8|public_component_race|full_identity_walk",
    "r8_second_walk_receipt_not_revoked|R8|public_component_race|full_identity_walk",
    "r9_return_field|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_return_envelope|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_return_capability|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_accept_context|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_disk_authority|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_root_creating_adapter|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_repair_debris|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_model_copy_bypass|R9|audit_to_geometry|strict_boundary_rejection",
    "r9_model_construct_bypass|R9|audit_to_geometry|strict_boundary_rejection",
    "r10_dup_outside_registry|R10|static_and_dup|governed_duplicate",
    "r10_dup_role_check_removed|R10|static_and_dup|governed_duplicate",
    "r10_duplicate_call_added|R10|static_and_dup|governed_duplicate",
    "r10_borrow_source|R10|static_and_dup|governed_duplicate",
    "r10_reopen_dot|R10|static_and_dup|governed_duplicate",
    "r10_unowned_close_generalized|R10|static_and_dup|governed_duplicate",
    "r10_source_closed|R10|static_and_dup|governed_duplicate",
    "r10_fsync_seam_restored|R10|static_and_dup|governed_duplicate",
    "r10_semantic_alias_removed|R10|static_and_dup|governed_duplicate",
)


def test_packet2c_repair_r11_selected_node_and_mutant_oracle(
    request: pytest.FixtureRequest,
) -> None:
    assert len(_P2C_LITERAL_MUTANT_ORACLE) == 162
    assert len(set(_P2C_LITERAL_MUTANT_ORACLE)) == 162
    canonical = "\n".join(sorted(_P2C_LITERAL_MUTANT_ORACLE)) + "\n"
    assert sha256(canonical.encode("ascii")).hexdigest() == (
        "8e480e8db983de7158a17bc1824e6be029b747f7494c522d5dc016b364c9edac"
    )
    generated_ids = (
        *_P2C_R1_MUTANTS,
        *_P2C_R2_MUTANTS,
        *_P2C_R3_MUTANTS,
        *_P2C_R4_MUTANTS,
        *_P2C_R5_MUTANTS,
        *_P2C_R6_AUDIT_MUTANTS,
        *_P2C_R6_STRUCTURED_NOTE_MUTANTS,
        *_P2C_R6_ALIAS_MUTANTS,
        *_P2C_R6_POINT_MUTANTS,
        *_P2C_R6_RESOURCE_MUTANTS,
        *_P2C_R7_MUTANTS,
        *_P2C_R8_MUTANTS,
        *_P2C_R9_MUTANTS,
        *_P2C_R10_MUTANTS,
    )
    literal_ids = tuple(line.split("|", 1)[0] for line in _P2C_LITERAL_MUTANT_ORACLE)
    assert len(generated_ids) == len(set(generated_ids)) == 162
    assert set(generated_ids) == set(literal_ids)
    assert request.node.name == "test_packet2c_repair_r11_selected_node_and_mutant_oracle"


_P2C_OWNED_REGION_MARKER = "# PACKET2C_" + "REPAIR2_OWNED_REGION_START"
_P2C_DECLARATION_PREFIXES = ("_P2C", "_packet2c", "test_packet2c")
_P2C_FORBIDDEN_PATH_CALLS = frozenset(
    {
        "rglob",
        "glob",
        "iterdir",
        "read_bytes",
        "read_text",
        "stat",
        "lstat",
        "exists",
        "is_file",
    }
)
_P2C_FORBIDDEN_PRODUCTION_HELPERS = frozenset(
    {
        "_ScratchAuditReader",
        "_checkpoint_path",
        "_confirm_final_inventory",
        "_confirm_pathname_revalidation",
        "_field_digest",
        "_require_checkpoint_inventory",
        "_require_known_audit_inventory",
    }
)


def _packet2c_ast_violations(source: str) -> tuple[str, ...]:
    marker_count = source.count(_P2C_OWNED_REGION_MARKER)
    if marker_count != 1:
        return (f"marker-count:{marker_count}",)
    marker_line = source[: source.index(_P2C_OWNED_REGION_MARKER)].count("\n") + 1
    tree = ast.parse(source)
    violations: list[str] = []

    for node in ast.walk(tree):
        node_line = vars(node).get("lineno", marker_line)
        if node_line >= marker_line:
            continue
        declared_names: tuple[str, ...] = ()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            declared_names = (node.name,)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            declared_names = (node.id,)
        elif isinstance(node, ast.arg):
            declared_names = (node.arg,)
        elif isinstance(node, ast.alias):
            declared_names = (node.asname or node.name.split(".")[-1],)
        for name in declared_names:
            if name.startswith(_P2C_DECLARATION_PREFIXES):
                violations.append(f"pre-marker-declaration:{node_line}:{name}")

    path_names = {"Path"}
    pathlib_names = {"pathlib"}
    io_names = {"io"}
    evaluator_names = {"evaluator"}
    builtin_open_names = {"open"}
    assignments: list[ast.Assign | ast.AnnAssign | ast.NamedExpr] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                local_name = alias.asname or alias.name.split(".")[0]
                if alias.name == "pathlib":
                    pathlib_names.add(local_name)
                elif alias.name == "io":
                    io_names.add(local_name)
                elif alias.name.endswith("g2_optimizer_evaluator"):
                    evaluator_names.add(local_name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if node.module == "pathlib" and alias.name == "Path":
                    path_names.add(alias.asname or alias.name)
                elif node.module == "io" and alias.name == "open":
                    builtin_open_names.add(alias.asname or alias.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            assignments.append(node)

    changed = True
    while changed:
        changed = False
        for assignment in assignments:
            value = assignment.value
            targets = (
                assignment.targets if isinstance(assignment, ast.Assign) else (assignment.target,)
            )
            target_names = {
                item.id
                for target in targets
                for item in ast.walk(target)
                if isinstance(item, ast.Name)
            }
            referenced_name = value.id if isinstance(value, ast.Name) else None
            referenced_attribute = (
                (value.value.id, value.attr)
                if isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name)
                else None
            )
            for alias_set, matches in (
                (path_names, referenced_name in path_names),
                (builtin_open_names, referenced_name in builtin_open_names),
            ):
                if matches and not target_names.issubset(alias_set):
                    alias_set.update(target_names)
                    changed = True
            if referenced_attribute is not None:
                base, attribute = referenced_attribute
                if (
                    base in pathlib_names
                    and attribute == "Path"
                    and not target_names.issubset(path_names)
                ):
                    path_names.update(target_names)
                    changed = True
                if (
                    base in io_names
                    and attribute == "open"
                    and not target_names.issubset(builtin_open_names)
                ):
                    builtin_open_names.update(target_names)
                    changed = True

    for node in ast.walk(tree):
        node_line = vars(node).get("lineno", 0)
        if node_line <= marker_line:
            continue
        if isinstance(node, ast.ImportFrom) and (
            node.module == "pathlib" or any(alias.name == "*" for alias in node.names)
        ):
            violations.append(f"owned-import:{node_line}")
        elif isinstance(node, ast.Import) and any(alias.name == "pathlib" for alias in node.names):
            violations.append(f"owned-import:{node_line}")
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        if isinstance(function, ast.Name):
            if function.id in path_names:
                violations.append(f"path-constructor:{node_line}")
            if function.id in builtin_open_names:
                violations.append(f"lexical-open:{node_line}")
            if function.id == "getattr":
                violations.append(f"dynamic-getattr:{node_line}")
            continue
        if not isinstance(function, ast.Attribute):
            continue
        if function.attr in _P2C_FORBIDDEN_PATH_CALLS:
            violations.append(f"forbidden-path-call:{node_line}:{function.attr}")
        if isinstance(function.value, ast.Name):
            base = function.value.id
            if base in pathlib_names and function.attr == "Path":
                violations.append(f"path-constructor:{node_line}")
            if base in io_names and function.attr == "open":
                violations.append(f"lexical-open:{node_line}")
            if base in evaluator_names and function.attr in _P2C_FORBIDDEN_PRODUCTION_HELPERS:
                violations.append(f"production-helper:{node_line}:{function.attr}")

    retained_class = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "_P2CRetainedAnchor"
        ),
        None,
    )
    if retained_class is None:
        violations.append("retained-anchor-missing")
    else:
        ancestor_acquisitions = 0
        for method in retained_class.body:
            if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(method):
                if not (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "os"
                    and node.func.attr == "open"
                ):
                    continue
                keyword_names = {keyword.arg for keyword in node.keywords}
                has_no_follow = len(node.args) >= 2 and "O_NOFOLLOW" in ast.unparse(node.args[1])
                is_ancestor = (
                    method.name == "__init__"
                    and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and node.args[0].value == "/"
                    and "dir_fd" not in keyword_names
                )
                if is_ancestor:
                    ancestor_acquisitions += 1
                elif "dir_fd" not in keyword_names:
                    violations.append(f"descendant-open-without-dir-fd:{node.lineno}")
                if not has_no_follow:
                    violations.append(f"oracle-open-without-nofollow:{node.lineno}")
        if ancestor_acquisitions != 1:
            violations.append(f"ancestor-anchor-count:{ancestor_acquisitions}")
    return tuple(sorted(violations))


def test_packet2c_repair2_r15_ast_forbids_post_entry_lexical_evidence() -> None:
    source = inspect.getsource(sys.modules[__name__])
    assert _packet2c_ast_violations(source) == ()


@pytest.mark.parametrize("attribute", tuple(sorted(_P2C_FORBIDDEN_PATH_CALLS)))
def test_packet2c_repair2_r15_ast_rejects_forbidden_path_calls(attribute: str) -> None:
    marker = _P2C_OWNED_REGION_MARKER
    synthetic_source = (
        f"{marker}\n"
        "class _P2CRetainedAnchor:\n"
        "    def __init__(self):\n"
        "        os.open('/', 0 | os.O_NOFOLLOW)\n"
        f"def test_packet2c_bad(value):\n    value.{attribute}()\n"
    )
    assert _packet2c_ast_violations(synthetic_source)


@pytest.mark.parametrize(
    "mutant_id,synthetic_body",
    (
        ("builtin-open", "def test_packet2c_bad():\n    open('artifact')\n"),
        ("io-open", "import io\ndef test_packet2c_bad():\n    io.open('artifact')\n"),
        (
            "path-alias",
            "from pathlib import Path as HiddenPath\n"
            "def test_packet2c_bad():\n    HiddenPath('artifact')\n",
        ),
        ("star-import", "from pathlib import *\n"),
        (
            "dynamic-getattr",
            "def test_packet2c_bad(value):\n    getattr(value, 'read_bytes')()\n",
        ),
        (
            "production-helper",
            "def test_packet2c_bad():\n    evaluator._confirm_final_inventory(())\n",
        ),
        (
            "descendant-without-dir-fd",
            "def snapshot(self):\n    os.open('leaf', 0 | os.O_NOFOLLOW)\n",
        ),
    ),
)
def test_packet2c_repair2_r15_ast_rejects_bypass_categories(
    mutant_id: str,
    synthetic_body: str,
) -> None:
    marker = _P2C_OWNED_REGION_MARKER
    if mutant_id == "descendant-without-dir-fd":
        retained_anchor = (
            "class _P2CRetainedAnchor:\n"
            "    def __init__(self):\n"
            "        os.open('/', 0 | os.O_NOFOLLOW)\n"
            f"    {synthetic_body.replace(chr(10), chr(10) + '    ')}"
        )
        synthetic_body = retained_anchor
    else:
        synthetic_body = (
            "class _P2CRetainedAnchor:\n"
            "    def __init__(self):\n"
            "        os.open('/', 0 | os.O_NOFOLLOW)\n"
            f"{synthetic_body}"
        )
    assert _packet2c_ast_violations(f"{marker}\n{synthetic_body}"), mutant_id


def test_packet2c_repair2_r15_ast_rejects_marker_placement_mutant() -> None:
    synthetic_source = (
        "_P2CBad = 1\n"
        f"{_P2C_OWNED_REGION_MARKER}\n"
        "class _P2CRetainedAnchor:\n"
        "    def __init__(self):\n"
        "        os.open('/', 0 | os.O_NOFOLLOW)\n"
    )
    assert any(
        violation.startswith("pre-marker-declaration:")
        for violation in _packet2c_ast_violations(synthetic_source)
    )


def test_packet2c_repair2_r14_strict_abrupt_token_union_and_child_reap(
    tmp_path: Path,
) -> None:
    case = _P2CQualificationCase(
        stage="requested_parent_fsync",
        position="before",
        failure_kind="process_exit",
    )
    root = tmp_path / "repair2-r14-qualification"
    spawn = multiprocessing.get_context("spawn")
    receive, send = spawn.Pipe(duplex=False)
    process = spawn.Process(
        target=_packet2c_qualification_exit_child,
        args=(case.model_dump_json(), str(root), send),
    )
    process.start()
    assert process.pid is not None
    send.close()
    assert receive.poll(20.0)
    token = _packet2c_receive_abrupt_token(receive, "qualification", process.pid)
    assert isinstance(token, _P2CQualificationAbruptToken)
    process.join(20.0)
    assert process.exitcode == token.exit_code == 84
    _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
    receive.close()
    process.close()
    assert not _packet2c_root_exists(root)

    wire = _packet2c_abrupt_wire(token)
    for alternate_kind in (
        "component_initial",
        "component_first_revalidation",
        "component_second_revalidation",
        "segment_adoption",
        "writer",
        "lifecycle",
        "cleanup",
    ):
        mutated = wire.replace(b'"qualification"', f'"{alternate_kind}"'.encode("ascii"), 1)
        with pytest.raises(ValidationError):
            _P2C_ABRUPT_TOKEN_ADAPTER.validate_json(mutated, strict=True)
    with pytest.raises(ValidationError):
        _P2C_ABRUPT_TOKEN_ADAPTER.validate_json(
            wire.replace(b'"consumed_public_call":true', b'"consumed_public_call":false', 1),
            strict=True,
        )


def test_packet2c_repair2_r16_shared_harness_captures_exact_oracle_roles(
    tmp_path: Path,
    _packet2c_shared_descriptor_harness: _P2CDescriptorHarnessEvidence,
) -> None:
    root = tmp_path / "repair2-r16-absent"
    first_observation = len(_packet2c_shared_descriptor_harness.captured)
    with _P2CRetainedAnchor(root) as anchor:
        assert anchor.snapshot() == ()
    captured = _packet2c_shared_descriptor_harness.captured[first_observation:]
    observed_roles = tuple(observation[1] for observation in captured)
    expected_roles = (
        "oracle_ancestor",
        *("oracle_component" for _ in root.parts[1:-1]),
    )
    assert observed_roles == expected_roles
    assert all(device > 0 and inode > 0 for _, _, device, inode in captured)


def test_packet2c_repair2_r12_full_audit_grammar_and_derived_lifecycle(
    tmp_path: Path,
) -> None:
    test_packet2c_repair2_redfirst_gap_cleanup_is_invalid(tmp_path)
    test_packet2c_repair2_redfirst_relabelled_lifecycle_is_invalid(tmp_path)
    test_packet2c_repair2_redfirst_manifestless_raw_digest_mismatch_rejected(tmp_path)


@pytest.mark.parametrize(
    "case",
    _P2C_QUALIFICATION_CASES,
    ids=lambda case: f"{case.stage}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair2_r13_public_qualification_rows(
    tmp_path: Path,
    case: _P2CQualificationCase,
) -> None:
    test_packet2c_repair_r4_qualification_matrix(tmp_path, case)


@pytest.mark.parametrize(
    "walk_stage",
    ("initial_parent", "first_revalidation", "second_revalidation"),
)
@pytest.mark.parametrize("failure_mode", ("syscall", "identity_mismatch"))
def test_packet2c_repair2_r13_public_component_rows(
    tmp_path: Path,
    walk_stage: evaluator._PathWalkStage,
    failure_mode: Literal["syscall", "identity_mismatch"],
) -> None:
    test_packet2c_component_index_faults_cover_complete_path_chain(
        tmp_path,
        walk_stage,
        failure_mode,
    )


@pytest.mark.parametrize(
    "case",
    _P2C_LIFECYCLE_CASES,
    ids=lambda case: f"{case.instance}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair2_r17_exact_nonwriter_lifecycle_rows(
    tmp_path: Path,
    case: _P2CLifecycleCase,
) -> None:
    test_packet2c_repair_r5_nonwriter_lifecycle_matrix(tmp_path, case)
    if case.failure_kind == "process_exit" or not _packet2c_failure_record_expected(case.instance):
        return
    record = evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(
        _packet2c_read_now(
            tmp_path / f"lifecycle-{case.instance}-{case.position}-{case.failure_kind}",
            "adjoint-failure.json",
        ),
        strict=True,
    )
    assert isinstance(record.failure_point, G2LifecycleFailurePoint)
    assert record.failure_point.instance == case.instance
    assert record.failure_point.position == case.position
    assert record.phase == (
        "initial_validation"
        if case.instance in {"segment_mkdir", "segment_root_fsync", "segment_open_identity"}
        else "cleanup"
    )


@pytest.mark.parametrize(
    "case",
    tuple(case for case in _P2C_WRITER_CASES if case.role == "accepted"),
    ids=lambda case: f"{case.substage}-{case.position}-{case.failure_kind}",
)
def test_packet2c_repair2_r17_exact_accepted_writer_rows(
    tmp_path: Path,
    case: _P2CWriterCase,
) -> None:
    test_packet2c_repair_r1_writer_matrix(tmp_path, case)
    if case.failure_kind == "process_exit":
        return
    if case.substage == "cleanup_unlink" and case.position == "before":
        assert "adjoint-failure.json" not in _packet2c_inventory(
            tmp_path / f"writer-{case.role}-{case.substage}-{case.position}-{case.failure_kind}"
        )
        return
    record = evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(
        _packet2c_read_now(
            tmp_path / f"writer-{case.role}-{case.substage}-{case.position}-{case.failure_kind}",
            "adjoint-failure.json",
        ),
        strict=True,
    )
    assert isinstance(record.failure_point, G2WriterFailurePoint)
    assert record.failure_point.role == "accepted"
    if case.substage in {"cleanup_unlink", "cleanup_fsync"}:
        assert (record.failure_point.substage, record.failure_point.position) == (
            "file_fsync",
            "after",
        )
        assert len(record.secondary_failures) == 1
        secondary = record.secondary_failures[0]
        assert secondary.secondary_kind == "atomic_cleanup"
        assert (secondary.substage, secondary.position) == (case.substage, case.position)
    else:
        assert (record.failure_point.substage, record.failure_point.position) == (
            case.substage,
            case.position,
        )
        assert record.secondary_failures == ()


_P2C_LITERAL_WRITER_KEYS: tuple[str, ...] = (
    "raw|parent_open|before|oserror",
    "raw|parent_open|before|keyboard_interrupt",
    "raw|parent_open|before|process_exit",
    "raw|parent_open|after|oserror",
    "raw|parent_open|after|keyboard_interrupt",
    "raw|parent_open|after|process_exit",
    "raw|temporary_open|before|oserror",
    "raw|temporary_open|before|keyboard_interrupt",
    "raw|temporary_open|before|process_exit",
    "raw|temporary_open|after|oserror",
    "raw|temporary_open|after|keyboard_interrupt",
    "raw|temporary_open|after|process_exit",
    "raw|write_first|before|oserror",
    "raw|write_first|before|keyboard_interrupt",
    "raw|write_first|before|process_exit",
    "raw|write_first|after|oserror",
    "raw|write_first|after|keyboard_interrupt",
    "raw|write_first|after|process_exit",
    "raw|write_middle|before|oserror",
    "raw|write_middle|before|keyboard_interrupt",
    "raw|write_middle|before|process_exit",
    "raw|write_middle|after|oserror",
    "raw|write_middle|after|keyboard_interrupt",
    "raw|write_middle|after|process_exit",
    "raw|write_final|before|oserror",
    "raw|write_final|before|keyboard_interrupt",
    "raw|write_final|before|process_exit",
    "raw|write_final|after|oserror",
    "raw|write_final|after|keyboard_interrupt",
    "raw|write_final|after|process_exit",
    "raw|stream_flush|before|oserror",
    "raw|stream_flush|before|keyboard_interrupt",
    "raw|stream_flush|before|process_exit",
    "raw|stream_flush|after|oserror",
    "raw|stream_flush|after|keyboard_interrupt",
    "raw|stream_flush|after|process_exit",
    "raw|file_fsync|before|oserror",
    "raw|file_fsync|before|keyboard_interrupt",
    "raw|file_fsync|before|process_exit",
    "raw|file_fsync|after|oserror",
    "raw|file_fsync|after|keyboard_interrupt",
    "raw|file_fsync|after|process_exit",
    "raw|replace|before|oserror",
    "raw|replace|before|keyboard_interrupt",
    "raw|replace|before|process_exit",
    "raw|replace|after|oserror",
    "raw|replace|after|keyboard_interrupt",
    "raw|replace|after|process_exit",
    "raw|parent_fsync|before|oserror",
    "raw|parent_fsync|before|keyboard_interrupt",
    "raw|parent_fsync|before|process_exit",
    "raw|parent_fsync|after|oserror",
    "raw|parent_fsync|after|keyboard_interrupt",
    "raw|parent_fsync|after|process_exit",
    "raw|file_close|before|oserror",
    "raw|file_close|before|keyboard_interrupt",
    "raw|file_close|before|process_exit",
    "raw|file_close|after|oserror",
    "raw|file_close|after|keyboard_interrupt",
    "raw|file_close|after|process_exit",
    "raw|cleanup_unlink|before|oserror",
    "raw|cleanup_unlink|before|keyboard_interrupt",
    "raw|cleanup_unlink|before|process_exit",
    "raw|cleanup_unlink|after|oserror",
    "raw|cleanup_unlink|after|keyboard_interrupt",
    "raw|cleanup_unlink|after|process_exit",
    "raw|cleanup_fsync|before|oserror",
    "raw|cleanup_fsync|before|keyboard_interrupt",
    "raw|cleanup_fsync|before|process_exit",
    "raw|cleanup_fsync|after|oserror",
    "raw|cleanup_fsync|after|keyboard_interrupt",
    "raw|cleanup_fsync|after|process_exit",
    "manifest|parent_open|before|oserror",
    "manifest|parent_open|before|keyboard_interrupt",
    "manifest|parent_open|before|process_exit",
    "manifest|parent_open|after|oserror",
    "manifest|parent_open|after|keyboard_interrupt",
    "manifest|parent_open|after|process_exit",
    "manifest|temporary_open|before|oserror",
    "manifest|temporary_open|before|keyboard_interrupt",
    "manifest|temporary_open|before|process_exit",
    "manifest|temporary_open|after|oserror",
    "manifest|temporary_open|after|keyboard_interrupt",
    "manifest|temporary_open|after|process_exit",
    "manifest|write_first|before|oserror",
    "manifest|write_first|before|keyboard_interrupt",
    "manifest|write_first|before|process_exit",
    "manifest|write_first|after|oserror",
    "manifest|write_first|after|keyboard_interrupt",
    "manifest|write_first|after|process_exit",
    "manifest|write_middle|before|oserror",
    "manifest|write_middle|before|keyboard_interrupt",
    "manifest|write_middle|before|process_exit",
    "manifest|write_middle|after|oserror",
    "manifest|write_middle|after|keyboard_interrupt",
    "manifest|write_middle|after|process_exit",
    "manifest|write_final|before|oserror",
    "manifest|write_final|before|keyboard_interrupt",
    "manifest|write_final|before|process_exit",
    "manifest|write_final|after|oserror",
    "manifest|write_final|after|keyboard_interrupt",
    "manifest|write_final|after|process_exit",
    "manifest|stream_flush|before|oserror",
    "manifest|stream_flush|before|keyboard_interrupt",
    "manifest|stream_flush|before|process_exit",
    "manifest|stream_flush|after|oserror",
    "manifest|stream_flush|after|keyboard_interrupt",
    "manifest|stream_flush|after|process_exit",
    "manifest|file_fsync|before|oserror",
    "manifest|file_fsync|before|keyboard_interrupt",
    "manifest|file_fsync|before|process_exit",
    "manifest|file_fsync|after|oserror",
    "manifest|file_fsync|after|keyboard_interrupt",
    "manifest|file_fsync|after|process_exit",
    "manifest|replace|before|oserror",
    "manifest|replace|before|keyboard_interrupt",
    "manifest|replace|before|process_exit",
    "manifest|replace|after|oserror",
    "manifest|replace|after|keyboard_interrupt",
    "manifest|replace|after|process_exit",
    "manifest|parent_fsync|before|oserror",
    "manifest|parent_fsync|before|keyboard_interrupt",
    "manifest|parent_fsync|before|process_exit",
    "manifest|parent_fsync|after|oserror",
    "manifest|parent_fsync|after|keyboard_interrupt",
    "manifest|parent_fsync|after|process_exit",
    "manifest|file_close|before|oserror",
    "manifest|file_close|before|keyboard_interrupt",
    "manifest|file_close|before|process_exit",
    "manifest|file_close|after|oserror",
    "manifest|file_close|after|keyboard_interrupt",
    "manifest|file_close|after|process_exit",
    "manifest|cleanup_unlink|before|oserror",
    "manifest|cleanup_unlink|before|keyboard_interrupt",
    "manifest|cleanup_unlink|before|process_exit",
    "manifest|cleanup_unlink|after|oserror",
    "manifest|cleanup_unlink|after|keyboard_interrupt",
    "manifest|cleanup_unlink|after|process_exit",
    "manifest|cleanup_fsync|before|oserror",
    "manifest|cleanup_fsync|before|keyboard_interrupt",
    "manifest|cleanup_fsync|before|process_exit",
    "manifest|cleanup_fsync|after|oserror",
    "manifest|cleanup_fsync|after|keyboard_interrupt",
    "manifest|cleanup_fsync|after|process_exit",
    "precleanup|parent_open|before|oserror",
    "precleanup|parent_open|before|keyboard_interrupt",
    "precleanup|parent_open|before|process_exit",
    "precleanup|parent_open|after|oserror",
    "precleanup|parent_open|after|keyboard_interrupt",
    "precleanup|parent_open|after|process_exit",
    "precleanup|temporary_open|before|oserror",
    "precleanup|temporary_open|before|keyboard_interrupt",
    "precleanup|temporary_open|before|process_exit",
    "precleanup|temporary_open|after|oserror",
    "precleanup|temporary_open|after|keyboard_interrupt",
    "precleanup|temporary_open|after|process_exit",
    "precleanup|write_first|before|oserror",
    "precleanup|write_first|before|keyboard_interrupt",
    "precleanup|write_first|before|process_exit",
    "precleanup|write_first|after|oserror",
    "precleanup|write_first|after|keyboard_interrupt",
    "precleanup|write_first|after|process_exit",
    "precleanup|write_middle|before|oserror",
    "precleanup|write_middle|before|keyboard_interrupt",
    "precleanup|write_middle|before|process_exit",
    "precleanup|write_middle|after|oserror",
    "precleanup|write_middle|after|keyboard_interrupt",
    "precleanup|write_middle|after|process_exit",
    "precleanup|write_final|before|oserror",
    "precleanup|write_final|before|keyboard_interrupt",
    "precleanup|write_final|before|process_exit",
    "precleanup|write_final|after|oserror",
    "precleanup|write_final|after|keyboard_interrupt",
    "precleanup|write_final|after|process_exit",
    "precleanup|stream_flush|before|oserror",
    "precleanup|stream_flush|before|keyboard_interrupt",
    "precleanup|stream_flush|before|process_exit",
    "precleanup|stream_flush|after|oserror",
    "precleanup|stream_flush|after|keyboard_interrupt",
    "precleanup|stream_flush|after|process_exit",
    "precleanup|file_fsync|before|oserror",
    "precleanup|file_fsync|before|keyboard_interrupt",
    "precleanup|file_fsync|before|process_exit",
    "precleanup|file_fsync|after|oserror",
    "precleanup|file_fsync|after|keyboard_interrupt",
    "precleanup|file_fsync|after|process_exit",
    "precleanup|replace|before|oserror",
    "precleanup|replace|before|keyboard_interrupt",
    "precleanup|replace|before|process_exit",
    "precleanup|replace|after|oserror",
    "precleanup|replace|after|keyboard_interrupt",
    "precleanup|replace|after|process_exit",
    "precleanup|parent_fsync|before|oserror",
    "precleanup|parent_fsync|before|keyboard_interrupt",
    "precleanup|parent_fsync|before|process_exit",
    "precleanup|parent_fsync|after|oserror",
    "precleanup|parent_fsync|after|keyboard_interrupt",
    "precleanup|parent_fsync|after|process_exit",
    "precleanup|file_close|before|oserror",
    "precleanup|file_close|before|keyboard_interrupt",
    "precleanup|file_close|before|process_exit",
    "precleanup|file_close|after|oserror",
    "precleanup|file_close|after|keyboard_interrupt",
    "precleanup|file_close|after|process_exit",
    "precleanup|cleanup_unlink|before|oserror",
    "precleanup|cleanup_unlink|before|keyboard_interrupt",
    "precleanup|cleanup_unlink|before|process_exit",
    "precleanup|cleanup_unlink|after|oserror",
    "precleanup|cleanup_unlink|after|keyboard_interrupt",
    "precleanup|cleanup_unlink|after|process_exit",
    "precleanup|cleanup_fsync|before|oserror",
    "precleanup|cleanup_fsync|before|keyboard_interrupt",
    "precleanup|cleanup_fsync|before|process_exit",
    "precleanup|cleanup_fsync|after|oserror",
    "precleanup|cleanup_fsync|after|keyboard_interrupt",
    "precleanup|cleanup_fsync|after|process_exit",
    "accepted|parent_open|before|oserror",
    "accepted|parent_open|before|keyboard_interrupt",
    "accepted|parent_open|before|process_exit",
    "accepted|parent_open|after|oserror",
    "accepted|parent_open|after|keyboard_interrupt",
    "accepted|parent_open|after|process_exit",
    "accepted|temporary_open|before|oserror",
    "accepted|temporary_open|before|keyboard_interrupt",
    "accepted|temporary_open|before|process_exit",
    "accepted|temporary_open|after|oserror",
    "accepted|temporary_open|after|keyboard_interrupt",
    "accepted|temporary_open|after|process_exit",
    "accepted|write_first|before|oserror",
    "accepted|write_first|before|keyboard_interrupt",
    "accepted|write_first|before|process_exit",
    "accepted|write_first|after|oserror",
    "accepted|write_first|after|keyboard_interrupt",
    "accepted|write_first|after|process_exit",
    "accepted|write_middle|before|oserror",
    "accepted|write_middle|before|keyboard_interrupt",
    "accepted|write_middle|before|process_exit",
    "accepted|write_middle|after|oserror",
    "accepted|write_middle|after|keyboard_interrupt",
    "accepted|write_middle|after|process_exit",
    "accepted|write_final|before|oserror",
    "accepted|write_final|before|keyboard_interrupt",
    "accepted|write_final|before|process_exit",
    "accepted|write_final|after|oserror",
    "accepted|write_final|after|keyboard_interrupt",
    "accepted|write_final|after|process_exit",
    "accepted|stream_flush|before|oserror",
    "accepted|stream_flush|before|keyboard_interrupt",
    "accepted|stream_flush|before|process_exit",
    "accepted|stream_flush|after|oserror",
    "accepted|stream_flush|after|keyboard_interrupt",
    "accepted|stream_flush|after|process_exit",
    "accepted|file_fsync|before|oserror",
    "accepted|file_fsync|before|keyboard_interrupt",
    "accepted|file_fsync|before|process_exit",
    "accepted|file_fsync|after|oserror",
    "accepted|file_fsync|after|keyboard_interrupt",
    "accepted|file_fsync|after|process_exit",
    "accepted|replace|before|oserror",
    "accepted|replace|before|keyboard_interrupt",
    "accepted|replace|before|process_exit",
    "accepted|replace|after|oserror",
    "accepted|replace|after|keyboard_interrupt",
    "accepted|replace|after|process_exit",
    "accepted|parent_fsync|before|oserror",
    "accepted|parent_fsync|before|keyboard_interrupt",
    "accepted|parent_fsync|before|process_exit",
    "accepted|parent_fsync|after|oserror",
    "accepted|parent_fsync|after|keyboard_interrupt",
    "accepted|parent_fsync|after|process_exit",
    "accepted|file_close|before|oserror",
    "accepted|file_close|before|keyboard_interrupt",
    "accepted|file_close|before|process_exit",
    "accepted|file_close|after|oserror",
    "accepted|file_close|after|keyboard_interrupt",
    "accepted|file_close|after|process_exit",
    "accepted|cleanup_unlink|before|oserror",
    "accepted|cleanup_unlink|before|keyboard_interrupt",
    "accepted|cleanup_unlink|before|process_exit",
    "accepted|cleanup_unlink|after|oserror",
    "accepted|cleanup_unlink|after|keyboard_interrupt",
    "accepted|cleanup_unlink|after|process_exit",
    "accepted|cleanup_fsync|before|oserror",
    "accepted|cleanup_fsync|before|keyboard_interrupt",
    "accepted|cleanup_fsync|before|process_exit",
    "accepted|cleanup_fsync|after|oserror",
    "accepted|cleanup_fsync|after|keyboard_interrupt",
    "accepted|cleanup_fsync|after|process_exit",
    "failure_record|parent_open|before|oserror",
    "failure_record|parent_open|before|keyboard_interrupt",
    "failure_record|parent_open|before|process_exit",
    "failure_record|parent_open|after|oserror",
    "failure_record|parent_open|after|keyboard_interrupt",
    "failure_record|parent_open|after|process_exit",
    "failure_record|temporary_open|before|oserror",
    "failure_record|temporary_open|before|keyboard_interrupt",
    "failure_record|temporary_open|before|process_exit",
    "failure_record|temporary_open|after|oserror",
    "failure_record|temporary_open|after|keyboard_interrupt",
    "failure_record|temporary_open|after|process_exit",
    "failure_record|write_first|before|oserror",
    "failure_record|write_first|before|keyboard_interrupt",
    "failure_record|write_first|before|process_exit",
    "failure_record|write_first|after|oserror",
    "failure_record|write_first|after|keyboard_interrupt",
    "failure_record|write_first|after|process_exit",
    "failure_record|write_middle|before|oserror",
    "failure_record|write_middle|before|keyboard_interrupt",
    "failure_record|write_middle|before|process_exit",
    "failure_record|write_middle|after|oserror",
    "failure_record|write_middle|after|keyboard_interrupt",
    "failure_record|write_middle|after|process_exit",
    "failure_record|write_final|before|oserror",
    "failure_record|write_final|before|keyboard_interrupt",
    "failure_record|write_final|before|process_exit",
    "failure_record|write_final|after|oserror",
    "failure_record|write_final|after|keyboard_interrupt",
    "failure_record|write_final|after|process_exit",
    "failure_record|stream_flush|before|oserror",
    "failure_record|stream_flush|before|keyboard_interrupt",
    "failure_record|stream_flush|before|process_exit",
    "failure_record|stream_flush|after|oserror",
    "failure_record|stream_flush|after|keyboard_interrupt",
    "failure_record|stream_flush|after|process_exit",
    "failure_record|file_fsync|before|oserror",
    "failure_record|file_fsync|before|keyboard_interrupt",
    "failure_record|file_fsync|before|process_exit",
    "failure_record|file_fsync|after|oserror",
    "failure_record|file_fsync|after|keyboard_interrupt",
    "failure_record|file_fsync|after|process_exit",
    "failure_record|replace|before|oserror",
    "failure_record|replace|before|keyboard_interrupt",
    "failure_record|replace|before|process_exit",
    "failure_record|replace|after|oserror",
    "failure_record|replace|after|keyboard_interrupt",
    "failure_record|replace|after|process_exit",
    "failure_record|parent_fsync|before|oserror",
    "failure_record|parent_fsync|before|keyboard_interrupt",
    "failure_record|parent_fsync|before|process_exit",
    "failure_record|parent_fsync|after|oserror",
    "failure_record|parent_fsync|after|keyboard_interrupt",
    "failure_record|parent_fsync|after|process_exit",
    "failure_record|file_close|before|oserror",
    "failure_record|file_close|before|keyboard_interrupt",
    "failure_record|file_close|before|process_exit",
    "failure_record|file_close|after|oserror",
    "failure_record|file_close|after|keyboard_interrupt",
    "failure_record|file_close|after|process_exit",
    "failure_record|cleanup_unlink|before|oserror",
    "failure_record|cleanup_unlink|before|keyboard_interrupt",
    "failure_record|cleanup_unlink|before|process_exit",
    "failure_record|cleanup_unlink|after|oserror",
    "failure_record|cleanup_unlink|after|keyboard_interrupt",
    "failure_record|cleanup_unlink|after|process_exit",
    "failure_record|cleanup_fsync|before|oserror",
    "failure_record|cleanup_fsync|before|keyboard_interrupt",
    "failure_record|cleanup_fsync|before|process_exit",
    "failure_record|cleanup_fsync|after|oserror",
    "failure_record|cleanup_fsync|after|keyboard_interrupt",
    "failure_record|cleanup_fsync|after|process_exit",
)

_P2C_LITERAL_QUALIFICATION_KEYS: tuple[str, ...] = (
    "requested_parent_fsync|before|oserror",
    "requested_parent_fsync|before|keyboard_interrupt",
    "requested_parent_fsync|before|process_exit",
    "requested_parent_fsync|after|oserror",
    "requested_parent_fsync|after|keyboard_interrupt",
    "requested_parent_fsync|after|process_exit",
    "requested_root_mkdir|before|oserror",
    "requested_root_mkdir|before|keyboard_interrupt",
    "requested_root_mkdir|before|process_exit",
    "requested_root_mkdir|after|oserror",
    "requested_root_mkdir|after|keyboard_interrupt",
    "requested_root_mkdir|after|process_exit",
    "requested_root_parent_fsync|before|oserror",
    "requested_root_parent_fsync|before|keyboard_interrupt",
    "requested_root_parent_fsync|before|process_exit",
    "requested_root_parent_fsync|after|oserror",
    "requested_root_parent_fsync|after|keyboard_interrupt",
    "requested_root_parent_fsync|after|process_exit",
    "requested_root_open|before|oserror",
    "requested_root_open|before|keyboard_interrupt",
    "requested_root_open|before|process_exit",
    "requested_root_open|after|oserror",
    "requested_root_open|after|keyboard_interrupt",
    "requested_root_open|after|process_exit",
    "requested_root_identity|before|oserror",
    "requested_root_identity|before|keyboard_interrupt",
    "requested_root_identity|before|process_exit",
    "requested_root_identity|after|oserror",
    "requested_root_identity|after|keyboard_interrupt",
    "requested_root_identity|after|process_exit",
    "qualification_mkdir|before|oserror",
    "qualification_mkdir|before|keyboard_interrupt",
    "qualification_mkdir|before|process_exit",
    "qualification_mkdir|after|oserror",
    "qualification_mkdir|after|keyboard_interrupt",
    "qualification_mkdir|after|process_exit",
    "qualification_root_fsync|before|oserror",
    "qualification_root_fsync|before|keyboard_interrupt",
    "qualification_root_fsync|before|process_exit",
    "qualification_root_fsync|after|oserror",
    "qualification_root_fsync|after|keyboard_interrupt",
    "qualification_root_fsync|after|process_exit",
    "qualification_open|before|oserror",
    "qualification_open|before|keyboard_interrupt",
    "qualification_open|before|process_exit",
    "qualification_open|after|oserror",
    "qualification_open|after|keyboard_interrupt",
    "qualification_open|after|process_exit",
    "qualification_identity|before|oserror",
    "qualification_identity|before|keyboard_interrupt",
    "qualification_identity|before|process_exit",
    "qualification_identity|after|oserror",
    "qualification_identity|after|keyboard_interrupt",
    "qualification_identity|after|process_exit",
    "qualification_temporary_open|before|oserror",
    "qualification_temporary_open|before|keyboard_interrupt",
    "qualification_temporary_open|before|process_exit",
    "qualification_temporary_open|after|oserror",
    "qualification_temporary_open|after|keyboard_interrupt",
    "qualification_temporary_open|after|process_exit",
    "qualification_write|before|oserror",
    "qualification_write|before|keyboard_interrupt",
    "qualification_write|before|process_exit",
    "qualification_write|after|oserror",
    "qualification_write|after|keyboard_interrupt",
    "qualification_write|after|process_exit",
    "qualification_flush|before|oserror",
    "qualification_flush|before|keyboard_interrupt",
    "qualification_flush|before|process_exit",
    "qualification_flush|after|oserror",
    "qualification_flush|after|keyboard_interrupt",
    "qualification_flush|after|process_exit",
    "qualification_file_fsync|before|oserror",
    "qualification_file_fsync|before|keyboard_interrupt",
    "qualification_file_fsync|before|process_exit",
    "qualification_file_fsync|after|oserror",
    "qualification_file_fsync|after|keyboard_interrupt",
    "qualification_file_fsync|after|process_exit",
    "qualification_replace|before|oserror",
    "qualification_replace|before|keyboard_interrupt",
    "qualification_replace|before|process_exit",
    "qualification_replace|after|oserror",
    "qualification_replace|after|keyboard_interrupt",
    "qualification_replace|after|process_exit",
    "qualification_directory_fsync|before|oserror",
    "qualification_directory_fsync|before|keyboard_interrupt",
    "qualification_directory_fsync|before|process_exit",
    "qualification_directory_fsync|after|oserror",
    "qualification_directory_fsync|after|keyboard_interrupt",
    "qualification_directory_fsync|after|process_exit",
    "qualification_unlink|before|oserror",
    "qualification_unlink|before|keyboard_interrupt",
    "qualification_unlink|before|process_exit",
    "qualification_unlink|after|oserror",
    "qualification_unlink|after|keyboard_interrupt",
    "qualification_unlink|after|process_exit",
    "qualification_rmdir|before|oserror",
    "qualification_rmdir|before|keyboard_interrupt",
    "qualification_rmdir|before|process_exit",
    "qualification_rmdir|after|oserror",
    "qualification_rmdir|after|keyboard_interrupt",
    "qualification_rmdir|after|process_exit",
    "qualification_final_root_fsync|before|oserror",
    "qualification_final_root_fsync|before|keyboard_interrupt",
    "qualification_final_root_fsync|before|process_exit",
    "qualification_final_root_fsync|after|oserror",
    "qualification_final_root_fsync|after|keyboard_interrupt",
    "qualification_final_root_fsync|after|process_exit",
)

_P2C_LITERAL_LIFECYCLE_KEYS: tuple[str, ...] = (
    "nonwriter|segment_mkdir|before|oserror",
    "nonwriter|segment_mkdir|before|keyboard_interrupt",
    "nonwriter|segment_mkdir|before|process_exit",
    "nonwriter|segment_mkdir|after|oserror",
    "nonwriter|segment_mkdir|after|keyboard_interrupt",
    "nonwriter|segment_mkdir|after|process_exit",
    "nonwriter|segment_root_fsync|before|oserror",
    "nonwriter|segment_root_fsync|before|keyboard_interrupt",
    "nonwriter|segment_root_fsync|before|process_exit",
    "nonwriter|segment_root_fsync|after|oserror",
    "nonwriter|segment_root_fsync|after|keyboard_interrupt",
    "nonwriter|segment_root_fsync|after|process_exit",
    "nonwriter|segment_open_identity|before|oserror",
    "nonwriter|segment_open_identity|before|keyboard_interrupt",
    "nonwriter|segment_open_identity|before|process_exit",
    "nonwriter|segment_open_identity|after|oserror",
    "nonwriter|segment_open_identity|after|keyboard_interrupt",
    "nonwriter|segment_open_identity|after|process_exit",
    "nonwriter|checkpoint_unlink_first|before|oserror",
    "nonwriter|checkpoint_unlink_first|before|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_first|before|process_exit",
    "nonwriter|checkpoint_unlink_first|after|oserror",
    "nonwriter|checkpoint_unlink_first|after|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_first|after|process_exit",
    "nonwriter|checkpoint_unlink_interior|before|oserror",
    "nonwriter|checkpoint_unlink_interior|before|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_interior|before|process_exit",
    "nonwriter|checkpoint_unlink_interior|after|oserror",
    "nonwriter|checkpoint_unlink_interior|after|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_interior|after|process_exit",
    "nonwriter|checkpoint_unlink_last|before|oserror",
    "nonwriter|checkpoint_unlink_last|before|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_last|before|process_exit",
    "nonwriter|checkpoint_unlink_last|after|oserror",
    "nonwriter|checkpoint_unlink_last|after|keyboard_interrupt",
    "nonwriter|checkpoint_unlink_last|after|process_exit",
    "nonwriter|checkpoint_manifest_unlink|before|oserror",
    "nonwriter|checkpoint_manifest_unlink|before|keyboard_interrupt",
    "nonwriter|checkpoint_manifest_unlink|before|process_exit",
    "nonwriter|checkpoint_manifest_unlink|after|oserror",
    "nonwriter|checkpoint_manifest_unlink|after|keyboard_interrupt",
    "nonwriter|checkpoint_manifest_unlink|after|process_exit",
    "nonwriter|segment_cleanup_fsync|before|oserror",
    "nonwriter|segment_cleanup_fsync|before|keyboard_interrupt",
    "nonwriter|segment_cleanup_fsync|before|process_exit",
    "nonwriter|segment_cleanup_fsync|after|oserror",
    "nonwriter|segment_cleanup_fsync|after|keyboard_interrupt",
    "nonwriter|segment_cleanup_fsync|after|process_exit",
    "nonwriter|segment_rmdir|before|oserror",
    "nonwriter|segment_rmdir|before|keyboard_interrupt",
    "nonwriter|segment_rmdir|before|process_exit",
    "nonwriter|segment_rmdir|after|oserror",
    "nonwriter|segment_rmdir|after|keyboard_interrupt",
    "nonwriter|segment_rmdir|after|process_exit",
    "nonwriter|segment_removal_root_fsync|before|oserror",
    "nonwriter|segment_removal_root_fsync|before|keyboard_interrupt",
    "nonwriter|segment_removal_root_fsync|before|process_exit",
    "nonwriter|segment_removal_root_fsync|after|oserror",
    "nonwriter|segment_removal_root_fsync|after|keyboard_interrupt",
    "nonwriter|segment_removal_root_fsync|after|process_exit",
    "nonwriter|first_pathname_revalidation|before|oserror",
    "nonwriter|first_pathname_revalidation|before|keyboard_interrupt",
    "nonwriter|first_pathname_revalidation|before|process_exit",
    "nonwriter|first_pathname_revalidation|after|oserror",
    "nonwriter|first_pathname_revalidation|after|keyboard_interrupt",
    "nonwriter|first_pathname_revalidation|after|process_exit",
    "nonwriter|precleanup_unlink|before|oserror",
    "nonwriter|precleanup_unlink|before|keyboard_interrupt",
    "nonwriter|precleanup_unlink|before|process_exit",
    "nonwriter|precleanup_unlink|after|oserror",
    "nonwriter|precleanup_unlink|after|keyboard_interrupt",
    "nonwriter|precleanup_unlink|after|process_exit",
    "nonwriter|final_root_fsync|before|oserror",
    "nonwriter|final_root_fsync|before|keyboard_interrupt",
    "nonwriter|final_root_fsync|before|process_exit",
    "nonwriter|final_root_fsync|after|oserror",
    "nonwriter|final_root_fsync|after|keyboard_interrupt",
    "nonwriter|final_root_fsync|after|process_exit",
    "nonwriter|final_inventory|before|oserror",
    "nonwriter|final_inventory|before|keyboard_interrupt",
    "nonwriter|final_inventory|before|process_exit",
    "nonwriter|final_inventory|after|oserror",
    "nonwriter|final_inventory|after|keyboard_interrupt",
    "nonwriter|final_inventory|after|process_exit",
    "nonwriter|accepted_reread|before|oserror",
    "nonwriter|accepted_reread|before|keyboard_interrupt",
    "nonwriter|accepted_reread|before|process_exit",
    "nonwriter|accepted_reread|after|oserror",
    "nonwriter|accepted_reread|after|keyboard_interrupt",
    "nonwriter|accepted_reread|after|process_exit",
    "nonwriter|second_pathname_revalidation|before|oserror",
    "nonwriter|second_pathname_revalidation|before|keyboard_interrupt",
    "nonwriter|second_pathname_revalidation|before|process_exit",
    "nonwriter|second_pathname_revalidation|after|oserror",
    "nonwriter|second_pathname_revalidation|after|keyboard_interrupt",
    "nonwriter|second_pathname_revalidation|after|process_exit",
    "nonwriter|adapter_exit_first|before|oserror",
    "nonwriter|adapter_exit_first|before|keyboard_interrupt",
    "nonwriter|adapter_exit_first|before|process_exit",
    "nonwriter|adapter_exit_first|after|oserror",
    "nonwriter|adapter_exit_first|after|keyboard_interrupt",
    "nonwriter|adapter_exit_first|after|process_exit",
    "nonwriter|adapter_exit_middle|before|oserror",
    "nonwriter|adapter_exit_middle|before|keyboard_interrupt",
    "nonwriter|adapter_exit_middle|before|process_exit",
    "nonwriter|adapter_exit_middle|after|oserror",
    "nonwriter|adapter_exit_middle|after|keyboard_interrupt",
    "nonwriter|adapter_exit_middle|after|process_exit",
    "nonwriter|adapter_exit_last|before|oserror",
    "nonwriter|adapter_exit_last|before|keyboard_interrupt",
    "nonwriter|adapter_exit_last|before|process_exit",
    "nonwriter|adapter_exit_last|after|oserror",
    "nonwriter|adapter_exit_last|after|keyboard_interrupt",
    "nonwriter|adapter_exit_last|after|process_exit",
    "nonwriter|capability_eligibility|before|oserror",
    "nonwriter|capability_eligibility|before|keyboard_interrupt",
    "nonwriter|capability_eligibility|before|process_exit",
    "nonwriter|capability_eligibility|after|oserror",
    "nonwriter|capability_eligibility|after|keyboard_interrupt",
    "nonwriter|capability_eligibility|after|process_exit",
    "nonwriter|capability_registry_insertion|before|oserror",
    "nonwriter|capability_registry_insertion|before|keyboard_interrupt",
    "nonwriter|capability_registry_insertion|before|process_exit",
    "nonwriter|capability_registry_insertion|after|oserror",
    "nonwriter|capability_registry_insertion|after|keyboard_interrupt",
    "nonwriter|capability_registry_insertion|after|process_exit",
    "nonwriter|result_handoff|before|oserror",
    "nonwriter|result_handoff|before|keyboard_interrupt",
    "nonwriter|result_handoff|before|process_exit",
    "nonwriter|result_handoff|after|oserror",
    "nonwriter|result_handoff|after|keyboard_interrupt",
    "nonwriter|result_handoff|after|process_exit",
    "accepted_writer|parent_open|before|oserror",
    "accepted_writer|parent_open|before|keyboard_interrupt",
    "accepted_writer|parent_open|before|process_exit",
    "accepted_writer|parent_open|after|oserror",
    "accepted_writer|parent_open|after|keyboard_interrupt",
    "accepted_writer|parent_open|after|process_exit",
    "accepted_writer|temporary_open|before|oserror",
    "accepted_writer|temporary_open|before|keyboard_interrupt",
    "accepted_writer|temporary_open|before|process_exit",
    "accepted_writer|temporary_open|after|oserror",
    "accepted_writer|temporary_open|after|keyboard_interrupt",
    "accepted_writer|temporary_open|after|process_exit",
    "accepted_writer|write_first|before|oserror",
    "accepted_writer|write_first|before|keyboard_interrupt",
    "accepted_writer|write_first|before|process_exit",
    "accepted_writer|write_first|after|oserror",
    "accepted_writer|write_first|after|keyboard_interrupt",
    "accepted_writer|write_first|after|process_exit",
    "accepted_writer|write_middle|before|oserror",
    "accepted_writer|write_middle|before|keyboard_interrupt",
    "accepted_writer|write_middle|before|process_exit",
    "accepted_writer|write_middle|after|oserror",
    "accepted_writer|write_middle|after|keyboard_interrupt",
    "accepted_writer|write_middle|after|process_exit",
    "accepted_writer|write_final|before|oserror",
    "accepted_writer|write_final|before|keyboard_interrupt",
    "accepted_writer|write_final|before|process_exit",
    "accepted_writer|write_final|after|oserror",
    "accepted_writer|write_final|after|keyboard_interrupt",
    "accepted_writer|write_final|after|process_exit",
    "accepted_writer|stream_flush|before|oserror",
    "accepted_writer|stream_flush|before|keyboard_interrupt",
    "accepted_writer|stream_flush|before|process_exit",
    "accepted_writer|stream_flush|after|oserror",
    "accepted_writer|stream_flush|after|keyboard_interrupt",
    "accepted_writer|stream_flush|after|process_exit",
    "accepted_writer|file_fsync|before|oserror",
    "accepted_writer|file_fsync|before|keyboard_interrupt",
    "accepted_writer|file_fsync|before|process_exit",
    "accepted_writer|file_fsync|after|oserror",
    "accepted_writer|file_fsync|after|keyboard_interrupt",
    "accepted_writer|file_fsync|after|process_exit",
    "accepted_writer|replace|before|oserror",
    "accepted_writer|replace|before|keyboard_interrupt",
    "accepted_writer|replace|before|process_exit",
    "accepted_writer|replace|after|oserror",
    "accepted_writer|replace|after|keyboard_interrupt",
    "accepted_writer|replace|after|process_exit",
    "accepted_writer|parent_fsync|before|oserror",
    "accepted_writer|parent_fsync|before|keyboard_interrupt",
    "accepted_writer|parent_fsync|before|process_exit",
    "accepted_writer|parent_fsync|after|oserror",
    "accepted_writer|parent_fsync|after|keyboard_interrupt",
    "accepted_writer|parent_fsync|after|process_exit",
    "accepted_writer|file_close|before|oserror",
    "accepted_writer|file_close|before|keyboard_interrupt",
    "accepted_writer|file_close|before|process_exit",
    "accepted_writer|file_close|after|oserror",
    "accepted_writer|file_close|after|keyboard_interrupt",
    "accepted_writer|file_close|after|process_exit",
    "accepted_writer|cleanup_unlink|before|oserror",
    "accepted_writer|cleanup_unlink|before|keyboard_interrupt",
    "accepted_writer|cleanup_unlink|before|process_exit",
    "accepted_writer|cleanup_unlink|after|oserror",
    "accepted_writer|cleanup_unlink|after|keyboard_interrupt",
    "accepted_writer|cleanup_unlink|after|process_exit",
    "accepted_writer|cleanup_fsync|before|oserror",
    "accepted_writer|cleanup_fsync|before|keyboard_interrupt",
    "accepted_writer|cleanup_fsync|before|process_exit",
    "accepted_writer|cleanup_fsync|after|oserror",
    "accepted_writer|cleanup_fsync|after|keyboard_interrupt",
    "accepted_writer|cleanup_fsync|after|process_exit",
)

_P2C_LITERAL_RACE_KEYS: tuple[str, ...] = (
    "before_leaf_create|level_a|directory_replacement",
    "before_leaf_create|level_a|symlink_substitution",
    "before_leaf_create|level_b|directory_replacement",
    "before_leaf_create|level_b|symlink_substitution",
    "before_leaf_create|requested_parent|directory_replacement",
    "before_leaf_create|requested_parent|symlink_substitution",
    "before_first_checkpoint_write|level_a|directory_replacement",
    "before_first_checkpoint_write|level_a|symlink_substitution",
    "before_first_checkpoint_write|level_b|directory_replacement",
    "before_first_checkpoint_write|level_b|symlink_substitution",
    "before_first_checkpoint_write|requested_parent|directory_replacement",
    "before_first_checkpoint_write|requested_parent|symlink_substitution",
    "before_first_checkpoint_write|scratch_leaf|directory_replacement",
    "before_first_checkpoint_write|scratch_leaf|symlink_substitution",
    "before_first_revalidation|level_a|directory_replacement",
    "before_first_revalidation|level_a|symlink_substitution",
    "before_first_revalidation|level_b|directory_replacement",
    "before_first_revalidation|level_b|symlink_substitution",
    "before_first_revalidation|requested_parent|directory_replacement",
    "before_first_revalidation|requested_parent|symlink_substitution",
    "before_first_revalidation|scratch_leaf|directory_replacement",
    "before_first_revalidation|scratch_leaf|symlink_substitution",
    "after_first_revalidation|level_a|directory_replacement",
    "after_first_revalidation|level_a|symlink_substitution",
    "after_first_revalidation|level_b|directory_replacement",
    "after_first_revalidation|level_b|symlink_substitution",
    "after_first_revalidation|requested_parent|directory_replacement",
    "after_first_revalidation|requested_parent|symlink_substitution",
    "after_first_revalidation|scratch_leaf|directory_replacement",
    "after_first_revalidation|scratch_leaf|symlink_substitution",
    "before_second_revalidation|level_a|directory_replacement",
    "before_second_revalidation|level_a|symlink_substitution",
    "before_second_revalidation|level_b|directory_replacement",
    "before_second_revalidation|level_b|symlink_substitution",
    "before_second_revalidation|requested_parent|directory_replacement",
    "before_second_revalidation|requested_parent|symlink_substitution",
    "before_second_revalidation|scratch_leaf|directory_replacement",
    "before_second_revalidation|scratch_leaf|symlink_substitution",
)

_P2C_LITERAL_SEGMENT_ADOPTION_KEYS: tuple[str, ...] = (
    "segment_mkdir|before|oserror",
    "segment_mkdir|before|keyboard_interrupt",
    "segment_mkdir|before|process_exit",
    "segment_mkdir|after|oserror",
    "segment_mkdir|after|keyboard_interrupt",
    "segment_mkdir|after|process_exit",
    "segment_root_fsync|before|oserror",
    "segment_root_fsync|before|keyboard_interrupt",
    "segment_root_fsync|before|process_exit",
    "segment_root_fsync|after|oserror",
    "segment_root_fsync|after|keyboard_interrupt",
    "segment_root_fsync|after|process_exit",
    "segment_open|before|oserror",
    "segment_open|before|keyboard_interrupt",
    "segment_open|before|process_exit",
    "segment_open|after|oserror",
    "segment_open|after|keyboard_interrupt",
    "segment_open|after|process_exit",
    "segment_identity|before|oserror",
    "segment_identity|before|keyboard_interrupt",
    "segment_identity|before|process_exit",
    "segment_identity|after|oserror",
    "segment_identity|after|keyboard_interrupt",
    "segment_identity|after|process_exit",
)

_P2C_LITERAL_DESCRIPTOR_KEYS: tuple[str, ...] = (
    "hook|first|before|oserror",
    "hook|first|before|keyboard_interrupt",
    "hook|first|after|oserror",
    "hook|first|after|keyboard_interrupt",
    "hook|middle|before|oserror",
    "hook|middle|before|keyboard_interrupt",
    "hook|middle|after|oserror",
    "hook|middle|after|keyboard_interrupt",
    "hook|last|before|oserror",
    "hook|last|before|keyboard_interrupt",
    "hook|last|after|oserror",
    "hook|last|after|keyboard_interrupt",
    "real_close|first|post_close_oserror",
    "real_close|middle|post_close_oserror",
    "real_close|last|post_close_oserror",
)

_P2C_LITERAL_SUCCESSFUL_POINT_KEYS: tuple[str, ...] = (
    "setup|scratch_preflight|integrator_construction|singleton|before|_CountingIntegrator",
    "setup|scratch_preflight|operator_construction|singleton|before|_CountingSpectralOperators",
    "setup|scratch_preflight|operator_construction|singleton|after|_CountingSpectralOperators",
    "setup|scratch_preflight|integrator_construction|singleton|after|_CountingIntegrator",
    "setup|scratch_preflight|registry_configuration|singleton|before|_registry_configuration",
    "setup|scratch_preflight|registry_configuration|singleton|after|_registry_configuration",
    "setup|scratch_preflight|registry_entry|singleton|before|context.backing_registry+_LiveBackingRegistry.__enter__",
    "setup|scratch_preflight|registry_entry|singleton|after|context.backing_registry+_LiveBackingRegistry.__enter__",
    "computation|initial_validation|accepted_state_projection|singleton|before|operators.project+_canonical_field",
    "computation|initial_validation|accepted_state_projection|singleton|after|operators.project+_canonical_field",
    "computation|initial_validation|accepted_state_registration|singleton|before|registry.register_array",
    "computation|initial_validation|accepted_state_registration|singleton|after|registry.register_array",
    "computation|initial_validation|accepted_state_structure|singleton|before|_require_structure",
    "computation|initial_validation|accepted_state_structure|singleton|after|_require_structure",
    "computation|initial_validation|accepted_initial_digest|singleton|before|_field_digest",
    "computation|initial_validation|accepted_initial_digest|singleton|after|_field_digest",
    "computation|initial_validation|initial_enstrophy_validation|singleton|before|_direct_enstrophy+target_check",
    "computation|initial_validation|initial_enstrophy_validation|singleton|after|_direct_enstrophy+target_check",
    "computation|initial_validation|step_zero_metadata|checkpoint:0:0|before|_checkpoint_metadata",
    "computation|initial_validation|step_zero_metadata|checkpoint:0:0|after|_checkpoint_metadata",
    "computation|initial_validation|step_zero_raw_registration|checkpoint:0:0|before|registry.register_raw_checkpoint",
    "computation|initial_validation|step_zero_raw_registration|checkpoint:0:0|after|registry.register_raw_checkpoint",
    "computation|forward_step_write|forward_integrator_step|forward_step:1|before|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_integrator_step|forward_step:1|after|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:1|before|registry.replace_array",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:1|after|registry.replace_array",
    "computation|forward_step_write|forward_integrator_step|forward_step:2|before|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_integrator_step|forward_step:2|after|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:2|before|registry.replace_array",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:2|after|registry.replace_array",
    "computation|forward_step_write|forward_checkpoint_metadata|checkpoint:1:2|before|_checkpoint_metadata",
    "computation|forward_step_write|forward_checkpoint_metadata|checkpoint:1:2|after|_checkpoint_metadata",
    "computation|forward_step_write|forward_raw_registration|checkpoint:1:2|before|registry.register_raw_checkpoint",
    "computation|forward_step_write|forward_raw_registration|checkpoint:1:2|after|registry.register_raw_checkpoint",
    "computation|forward_step_write|forward_integrator_step|forward_step:3|before|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_integrator_step|forward_step:3|after|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:3|before|registry.replace_array",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:3|after|registry.replace_array",
    "computation|forward_step_write|forward_integrator_step|forward_step:4|before|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_integrator_step|forward_step:4|after|integrator.step+_canonical_field",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:4|before|registry.replace_array",
    "computation|forward_step_write|forward_state_registration_replace|forward_step:4|after|registry.replace_array",
    "computation|forward_step_write|forward_checkpoint_metadata|checkpoint:2:4|before|_checkpoint_metadata",
    "computation|forward_step_write|forward_checkpoint_metadata|checkpoint:2:4|after|_checkpoint_metadata",
    "computation|forward_step_write|forward_raw_registration|checkpoint:2:4|before|registry.register_raw_checkpoint",
    "computation|forward_step_write|forward_raw_registration|checkpoint:2:4|after|registry.register_raw_checkpoint",
    "computation|terminal_validation|terminal_state_structure|singleton|before|_require_structure",
    "computation|terminal_validation|terminal_state_structure|singleton|after|_require_structure",
    "computation|terminal_validation|terminal_state_digest|singleton|before|_field_digest",
    "computation|terminal_validation|terminal_state_digest|singleton|after|_field_digest",
    "computation|terminal_validation|objective_record_construction|singleton|before|_objective_record",
    "computation|terminal_validation|objective_record_construction|singleton|after|_objective_record",
    "computation|terminal_validation|terminal_covector_construction|singleton|before|_terminal_covector",
    "computation|terminal_validation|terminal_covector_construction|singleton|after|_terminal_covector",
    "computation|terminal_validation|terminal_covector_registration|singleton|before|registry.register_array",
    "computation|terminal_validation|terminal_covector_registration|singleton|after|registry.register_array",
    "computation|terminal_validation|terminal_covector_digest|singleton|before|_field_digest",
    "computation|terminal_validation|terminal_covector_digest|singleton|after|_field_digest",
    "computation|terminal_validation|terminal_covector_snapshot|singleton|before|freeze_optimizer_fourier_field",
    "computation|terminal_validation|terminal_covector_snapshot|singleton|after|freeze_optimizer_fourier_field",
    "computation|terminal_validation|terminal_covector_output_registration|singleton|before|registry.register_output",
    "computation|terminal_validation|terminal_covector_output_registration|singleton|after|registry.register_output",
    "computation|terminal_validation|accepted_state_release|singleton|before|registry.release",
    "computation|terminal_validation|accepted_state_release|singleton|after|registry.release",
    "computation|manifest_endpoint_validation|manifest_construction|singleton|before|G2CheckpointManifest.model_construction",
    "computation|manifest_endpoint_validation|manifest_construction|singleton|after|G2CheckpointManifest.model_construction",
    "computation|manifest_endpoint_validation|manifest_reread_validation|singleton|before|_require_manifest_file",
    "computation|manifest_endpoint_validation|manifest_reread_validation|singleton|after|_require_manifest_file",
    "computation|manifest_endpoint_validation|checkpoint_inventory_validation|singleton|before|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|checkpoint_inventory_validation|singleton|after|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|checkpoint_registry_validation|singleton|before|_checkpoint_registry_barrier",
    "computation|manifest_endpoint_validation|checkpoint_registry_validation|singleton|after|_checkpoint_registry_barrier",
    "computation|manifest_endpoint_validation|comparison_buffer_construction|singleton|before|_ComparisonBuffer",
    "computation|manifest_endpoint_validation|comparison_buffer_construction|singleton|after|_ComparisonBuffer",
    "computation|manifest_endpoint_validation|comparison_registration|singleton|before|registry.register_comparison",
    "computation|manifest_endpoint_validation|comparison_registration|singleton|after|registry.register_comparison",
    "computation|manifest_endpoint_validation|accepted_replay_projection|singleton|before|operators.project+_canonical_field",
    "computation|manifest_endpoint_validation|accepted_replay_projection|singleton|after|operators.project+_canonical_field",
    "computation|manifest_endpoint_validation|accepted_replay_registration|singleton|before|registry.register_array",
    "computation|manifest_endpoint_validation|accepted_replay_registration|singleton|after|registry.register_array",
    "computation|manifest_endpoint_validation|accepted_replay_digest_validation|singleton|before|_field_digest+byte_equality",
    "computation|manifest_endpoint_validation|accepted_replay_digest_validation|singleton|after|_field_digest+byte_equality",
    "computation|manifest_endpoint_validation|checkpoint_zero_comparison|checkpoint:0:0|before|adapter.compare_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|checkpoint_zero_comparison|checkpoint:0:0|after|adapter.compare_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|accepted_replay_release|singleton|before|registry.release",
    "computation|manifest_endpoint_validation|accepted_replay_release|singleton|after|registry.release",
    "computation|manifest_endpoint_validation|segment_history_empty_validation|segment:1:2:4|before|registry.require_no_segment_history",
    "computation|manifest_endpoint_validation|segment_history_empty_validation|segment:1:2:4|after|registry.require_no_segment_history",
    "computation|manifest_endpoint_validation|segment_manifest_validation|segment:1:2:4|before|_require_manifest_file",
    "computation|manifest_endpoint_validation|segment_manifest_validation|segment:1:2:4|after|_require_manifest_file",
    "computation|manifest_endpoint_validation|checkpoint_load_allocation|segment_endpoint:1:2:4:left:1:2|before|np.empty",
    "computation|manifest_endpoint_validation|checkpoint_load_allocation|segment_endpoint:1:2:4:left:1:2|after|np.empty",
    "computation|manifest_endpoint_validation|checkpoint_load_registration|segment_endpoint:1:2:4:left:1:2|before|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_load_registration|segment_endpoint:1:2:4:left:1:2|after|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_left_read_validation|segment_endpoint:1:2:4:left:1:2|before|adapter.read_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|checkpoint_left_read_validation|segment_endpoint:1:2:4:left:1:2|after|adapter.read_registered_checkpoint+digest_equality",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:1:2:4:2:0|before|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:1:2:4:2:0|after|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:1:2:4:2:0|before|registry.register_array",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:1:2:4:2:0|after|registry.register_array",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:1:2:4:3:1|before|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:1:2:4:3:1|after|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:1:2:4:3:1|before|registry.register_array",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:1:2:4:3:1|after|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_right_comparison_validation|segment_endpoint:1:2:4:right:2:4|before|adapter.compare_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|checkpoint_right_comparison_validation|segment_endpoint:1:2:4:right:2:4|after|adapter.compare_registered_checkpoint+digest_equality",
    "computation|adjoint_step|incoming_covector_digest|reverse:1:2:4:3:0|before|_field_digest",
    "computation|adjoint_step|incoming_covector_digest|reverse:1:2:4:3:0|after|_field_digest",
    "computation|adjoint_step|adjoint_integrator_step|reverse:1:2:4:3:0|before|integrator.step_with_adjoint",
    "computation|adjoint_step|adjoint_integrator_step|reverse:1:2:4:3:0|after|integrator.step_with_adjoint",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:1:2:4:3:0|before|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:1:2:4:3:0|after|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:1:2:4:3:0|before|memoryview_byte_equality",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:1:2:4:3:0|after|memoryview_byte_equality",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:1:2:4:3:0|before|_canonical_field",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:1:2:4:3:0|after|_canonical_field",
    "computation|adjoint_step|covector_registration_replace|reverse:1:2:4:3:0|before|registry.replace_array",
    "computation|adjoint_step|covector_registration_replace|reverse:1:2:4:3:0|after|registry.replace_array",
    "computation|adjoint_step|reverse_digest_record|reverse:1:2:4:3:0|before|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|reverse_digest_record|reverse:1:2:4:3:0|after|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|incoming_covector_digest|reverse:1:2:4:2:1|before|_field_digest",
    "computation|adjoint_step|incoming_covector_digest|reverse:1:2:4:2:1|after|_field_digest",
    "computation|adjoint_step|adjoint_integrator_step|reverse:1:2:4:2:1|before|integrator.step_with_adjoint",
    "computation|adjoint_step|adjoint_integrator_step|reverse:1:2:4:2:1|after|integrator.step_with_adjoint",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:1:2:4:2:1|before|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:1:2:4:2:1|after|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:1:2:4:2:1|before|memoryview_byte_equality",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:1:2:4:2:1|after|memoryview_byte_equality",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:1:2:4:2:1|before|_canonical_field",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:1:2:4:2:1|after|_canonical_field",
    "computation|adjoint_step|covector_registration_replace|reverse:1:2:4:2:1|before|registry.replace_array",
    "computation|adjoint_step|covector_registration_replace|reverse:1:2:4:2:1|after|registry.replace_array",
    "computation|adjoint_step|reverse_digest_record|reverse:1:2:4:2:1|before|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|reverse_digest_record|reverse:1:2:4:2:1|after|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:2:0|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:2:0|after|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:3:1|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:3:1|after|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:4:2|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:1:2:4:4:2|after|registry.release",
    "computation|manifest_endpoint_validation|post_segment_inventory_validation|segment:1:2:4|before|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|post_segment_inventory_validation|segment:1:2:4|after|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|segment_history_empty_validation|segment:0:0:2|before|registry.require_no_segment_history",
    "computation|manifest_endpoint_validation|segment_history_empty_validation|segment:0:0:2|after|registry.require_no_segment_history",
    "computation|manifest_endpoint_validation|segment_manifest_validation|segment:0:0:2|before|_require_manifest_file",
    "computation|manifest_endpoint_validation|segment_manifest_validation|segment:0:0:2|after|_require_manifest_file",
    "computation|manifest_endpoint_validation|checkpoint_load_allocation|segment_endpoint:0:0:2:left:0:0|before|np.empty",
    "computation|manifest_endpoint_validation|checkpoint_load_allocation|segment_endpoint:0:0:2:left:0:0|after|np.empty",
    "computation|manifest_endpoint_validation|checkpoint_load_registration|segment_endpoint:0:0:2:left:0:0|before|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_load_registration|segment_endpoint:0:0:2:left:0:0|after|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_left_read_validation|segment_endpoint:0:0:2:left:0:0|before|adapter.read_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|checkpoint_left_read_validation|segment_endpoint:0:0:2:left:0:0|after|adapter.read_registered_checkpoint+digest_equality",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:0:0:2:0:0|before|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:0:0:2:0:0|after|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:0:0:2:0:0|before|registry.register_array",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:0:0:2:0:0|after|registry.register_array",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:0:0:2:1:1|before|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_integrator_step|regeneration:0:0:2:1:1|after|integrator.step+_canonical_field",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:0:0:2:1:1|before|registry.register_array",
    "computation|segment_regeneration|regenerated_state_registration|regeneration:0:0:2:1:1|after|registry.register_array",
    "computation|manifest_endpoint_validation|checkpoint_right_comparison_validation|segment_endpoint:0:0:2:right:1:2|before|adapter.compare_registered_checkpoint+digest_equality",
    "computation|manifest_endpoint_validation|checkpoint_right_comparison_validation|segment_endpoint:0:0:2:right:1:2|after|adapter.compare_registered_checkpoint+digest_equality",
    "computation|adjoint_step|incoming_covector_digest|reverse:0:0:2:1:0|before|_field_digest",
    "computation|adjoint_step|incoming_covector_digest|reverse:0:0:2:1:0|after|_field_digest",
    "computation|adjoint_step|adjoint_integrator_step|reverse:0:0:2:1:0|before|integrator.step_with_adjoint",
    "computation|adjoint_step|adjoint_integrator_step|reverse:0:0:2:1:0|after|integrator.step_with_adjoint",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:0:0:2:1:0|before|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:0:0:2:1:0|after|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:0:0:2:1:0|before|memoryview_byte_equality",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:0:0:2:1:0|after|memoryview_byte_equality",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:0:0:2:1:0|before|_canonical_field",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:0:0:2:1:0|after|_canonical_field",
    "computation|adjoint_step|covector_registration_replace|reverse:0:0:2:1:0|before|registry.replace_array",
    "computation|adjoint_step|covector_registration_replace|reverse:0:0:2:1:0|after|registry.replace_array",
    "computation|adjoint_step|reverse_digest_record|reverse:0:0:2:1:0|before|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|reverse_digest_record|reverse:0:0:2:1:0|after|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|incoming_covector_digest|reverse:0:0:2:0:1|before|_field_digest",
    "computation|adjoint_step|incoming_covector_digest|reverse:0:0:2:0:1|after|_field_digest",
    "computation|adjoint_step|adjoint_integrator_step|reverse:0:0:2:0:1|before|integrator.step_with_adjoint",
    "computation|adjoint_step|adjoint_integrator_step|reverse:0:0:2:0:1|after|integrator.step_with_adjoint",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:0:0:2:0:1|before|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_canonicalization|reverse:0:0:2:0:1|after|_canonical_field",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:0:0:2:0:1|before|memoryview_byte_equality",
    "computation|adjoint_step|recomputed_endpoint_byte_equality|reverse:0:0:2:0:1|after|memoryview_byte_equality",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:0:0:2:0:1|before|_canonical_field",
    "computation|adjoint_step|initial_covector_canonicalization|reverse:0:0:2:0:1|after|_canonical_field",
    "computation|adjoint_step|covector_registration_replace|reverse:0:0:2:0:1|before|registry.replace_array",
    "computation|adjoint_step|covector_registration_replace|reverse:0:0:2:0:1|after|registry.replace_array",
    "computation|adjoint_step|reverse_digest_record|reverse:0:0:2:0:1|before|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|reverse_digest_record|reverse:0:0:2:0:1|after|G2ReverseStepDigest.model_construction",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:0:0|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:0:0|after|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:1:1|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:1:1|after|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:2:2|before|registry.release",
    "computation|adjoint_step|segment_token_release|segment_release:0:0:2:2:2|after|registry.release",
    "computation|manifest_endpoint_validation|post_segment_inventory_validation|segment:0:0:2|before|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|post_segment_inventory_validation|segment:0:0:2|after|_require_checkpoint_inventory",
    "computation|manifest_endpoint_validation|final_segment_history_empty_validation|singleton|before|registry.require_no_segment_history",
    "computation|manifest_endpoint_validation|final_segment_history_empty_validation|singleton|after|registry.require_no_segment_history",
    "computation|result_durability|initial_covector_structure|singleton|before|_require_structure",
    "computation|result_durability|initial_covector_structure|singleton|after|_require_structure",
    "computation|result_durability|initial_covector_digest|singleton|before|_field_digest",
    "computation|result_durability|initial_covector_digest|singleton|after|_field_digest",
    "computation|result_durability|initial_covector_snapshot|singleton|before|freeze_optimizer_fourier_field",
    "computation|result_durability|initial_covector_snapshot|singleton|after|freeze_optimizer_fourier_field",
    "computation|result_durability|initial_covector_output_registration|singleton|before|registry.register_output",
    "computation|result_durability|initial_covector_output_registration|singleton|after|registry.register_output",
    "computation|result_durability|terminal_snapshot_allocation|singleton|before|np.empty",
    "computation|result_durability|terminal_snapshot_allocation|singleton|after|np.empty",
    "computation|result_durability|terminal_reload_registration|singleton|before|registry.register_array",
    "computation|result_durability|terminal_reload_registration|singleton|after|registry.register_array",
    "computation|result_durability|terminal_checkpoint_read_validation|checkpoint:2:4|before|adapter.read_registered_checkpoint+digest_equality",
    "computation|result_durability|terminal_checkpoint_read_validation|checkpoint:2:4|after|adapter.read_registered_checkpoint+digest_equality",
    "computation|result_durability|terminal_snapshot_freeze|singleton|before|freeze_optimizer_fourier_field",
    "computation|result_durability|terminal_snapshot_freeze|singleton|after|freeze_optimizer_fourier_field",
    "computation|result_durability|terminal_output_registration|singleton|before|registry.register_output",
    "computation|result_durability|terminal_output_registration|singleton|after|registry.register_output",
    "computation|result_durability|terminal_physical_overlap|singleton|before|registry.require_terminal_physical_overlap",
    "computation|result_durability|terminal_physical_overlap|singleton|after|registry.require_terminal_physical_overlap",
    "computation|result_durability|terminal_reload_release|singleton|before|registry.release",
    "computation|result_durability|terminal_reload_release|singleton|after|registry.release",
    "computation|result_durability|operation_trace_finalize|singleton|before|trace.result",
    "computation|result_durability|operation_trace_finalize|singleton|after|trace.result",
    "computation|result_durability|storage_evidence|singleton|before|registry.storage_evidence",
    "computation|result_durability|storage_evidence|singleton|after|registry.storage_evidence",
    "computation|result_durability|accepted_payload_construction|singleton|before|_accepted_payload",
    "computation|result_durability|accepted_payload_construction|singleton|after|_accepted_payload",
    "computation|result_durability|accepted_payload_digest|singleton|before|canonical_payload_sha256",
    "computation|result_durability|accepted_payload_digest|singleton|after|canonical_payload_sha256",
    "computation|result_durability|precleanup_record_construction|singleton|before|G2PrecleanupAdjointRecord.model_construction+canonical_json",
    "computation|result_durability|precleanup_record_construction|singleton|after|G2PrecleanupAdjointRecord.model_construction+canonical_json",
    "computation|result_durability|precleanup_reread_validation|singleton|before|adapter.read_small+strict_model_equality",
    "computation|result_durability|precleanup_reread_validation|singleton|after|adapter.read_small+strict_model_equality",
    "finalization|cleanup|raw_token_release|checkpoint:0:0|before|registry.release",
    "finalization|cleanup|raw_token_release|checkpoint:0:0|after|registry.release",
    "finalization|cleanup|raw_token_release|checkpoint:1:2|before|registry.release",
    "finalization|cleanup|raw_token_release|checkpoint:1:2|after|registry.release",
    "finalization|cleanup|raw_token_release|checkpoint:2:4|before|registry.release",
    "finalization|cleanup|raw_token_release|checkpoint:2:4|after|registry.release",
    "finalization|cleanup|comparison_token_release|singleton|before|registry.release",
    "finalization|cleanup|comparison_token_release|singleton|after|registry.release",
    "finalization|cleanup|covector_token_release|singleton|before|registry.release",
    "finalization|cleanup|covector_token_release|singleton|after|registry.release",
    "finalization|cleanup|pending_output_construction|singleton|before|_PendingAdjointOutputs",
    "finalization|cleanup|pending_output_construction|singleton|after|_PendingAdjointOutputs",
    "finalization|cleanup|output_transfer_prepare|singleton|before|registry.prepare_output_transfers",
    "finalization|cleanup|output_transfer_prepare|singleton|after|registry.prepare_output_transfers",
    "finalization|cleanup|terminal_state_transfer|singleton|before|registry.transfer_output",
    "finalization|cleanup|terminal_state_transfer|singleton|after|registry.transfer_output",
    "finalization|cleanup|terminal_covector_transfer|singleton|before|registry.transfer_output",
    "finalization|cleanup|terminal_covector_transfer|singleton|after|registry.transfer_output",
    "finalization|cleanup|initial_covector_transfer|singleton|before|registry.transfer_output",
    "finalization|cleanup|initial_covector_transfer|singleton|after|registry.transfer_output",
    "finalization|cleanup|output_transfer_completion|singleton|before|registry.require_transfers_complete_and_empty",
    "finalization|cleanup|output_transfer_completion|singleton|after|registry.require_transfers_complete_and_empty",
    "finalization|cleanup|registry_exit|singleton|before|_LiveBackingRegistry.__exit__",
    "finalization|cleanup|registry_exit|singleton|after|_LiveBackingRegistry.__exit__",
    "finalization|cleanup|envelope_construction|singleton|before|G2AcceptedAdjointEnvelope.model_construction+canonical_json",
    "finalization|cleanup|envelope_construction|singleton|after|G2AcceptedAdjointEnvelope.model_construction+canonical_json",
    "finalization|cleanup|accepted_write_confirmation|singleton|before|accepted_writer_completion",
    "finalization|cleanup|accepted_write_confirmation|singleton|after|accepted_writer_completion",
    "finalization|cleanup|precleanup_removal_confirmation|singleton|before|precleanup_unlink_completion",
    "finalization|cleanup|precleanup_removal_confirmation|singleton|after|precleanup_unlink_completion",
    "finalization|cleanup|accepted_fsync_confirmation|singleton|before|final_root_fsync_completion",
    "finalization|cleanup|accepted_fsync_confirmation|singleton|after|final_root_fsync_completion",
    "finalization|cleanup|final_inventory_confirmation|singleton|before|_confirm_final_inventory",
    "finalization|cleanup|final_inventory_confirmation|singleton|after|_confirm_final_inventory",
    "finalization|cleanup|accepted_reread_confirmation|singleton|before|_confirm_accepted_reread",
    "finalization|cleanup|accepted_reread_confirmation|singleton|after|_confirm_accepted_reread",
    "finalization|cleanup|pathname_revalidation_confirmation|singleton|before|_confirm_pathname_revalidation",
    "finalization|cleanup|pathname_revalidation_confirmation|singleton|after|_confirm_pathname_revalidation",
    "finalization|cleanup|result_components_capture|singleton|before|result_components_tuple",
    "finalization|cleanup|result_components_capture|singleton|after|result_components_tuple",
)


def _packet2c_parametrize_literal_values(
    function: Callable[..., None],
    parameter_name: str,
) -> tuple[str, ...]:
    tree = ast.parse(inspect.getsource(function))
    definition = next(node for node in tree.body if isinstance(node, ast.FunctionDef))
    for decorator in definition.decorator_list:
        if not isinstance(decorator, ast.Call) or len(decorator.args) < 2:
            continue
        first = decorator.args[0]
        if not isinstance(first, ast.Constant) or first.value != parameter_name:
            continue
        values = ast.literal_eval(decorator.args[1])
        assert isinstance(values, tuple)
        assert all(isinstance(value, str) for value in values)
        return cast(tuple[str, ...], values)
    raise AssertionError(f"missing literal pytest parameter source: {parameter_name}")


def _packet2c_parametrize_range_values(
    function: Callable[..., None],
    parameter_name: str,
) -> tuple[int, ...]:
    tree = ast.parse(inspect.getsource(function))
    definition = next(node for node in tree.body if isinstance(node, ast.FunctionDef))
    for decorator in definition.decorator_list:
        if not isinstance(decorator, ast.Call) or len(decorator.args) < 2:
            continue
        first = decorator.args[0]
        source = decorator.args[1]
        if not isinstance(first, ast.Constant) or first.value != parameter_name:
            continue
        assert isinstance(source, ast.Call)
        assert isinstance(source.func, ast.Name) and source.func.id == "tuple"
        assert len(source.args) == 1 and not source.keywords
        range_call = source.args[0]
        assert isinstance(range_call, ast.Call)
        assert isinstance(range_call.func, ast.Name) and range_call.func.id == "range"
        assert len(range_call.args) == 1 and not range_call.keywords
        stop = ast.literal_eval(range_call.args[0])
        assert isinstance(stop, int)
        return tuple(range(stop))
    raise AssertionError(f"missing range pytest parameter source: {parameter_name}")


def _packet2c_descriptor_parameter_keys() -> tuple[str, ...]:
    descriptor_positions = _packet2c_parametrize_literal_values(
        test_packet2c_repair_r7_descriptor_close_matrix_barrier,
        "descriptor_position",
    )
    fault_positions = _packet2c_parametrize_literal_values(
        test_packet2c_repair_r7_descriptor_close_matrix_barrier,
        "fault_position",
    )
    failure_kinds = _packet2c_parametrize_literal_values(
        test_packet2c_repair_r7_descriptor_close_matrix_barrier,
        "failure_kind",
    )
    real_positions = _packet2c_parametrize_literal_values(
        test_packet2c_repair_r7_descriptor_close_matrix_real,
        "descriptor_position",
    )
    return tuple(
        f"hook|{descriptor_position}|{position}|{failure}"
        for descriptor_position in descriptor_positions
        for position in fault_positions
        for failure in failure_kinds
    ) + tuple(
        f"real_close|{descriptor_position}|post_close_oserror"
        for descriptor_position in real_positions
    )


def _packet2c_observe_successful_point_keys(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[str, ...]:
    observed: list[str] = []

    def observe(
        point: G2FailurePoint,
        position: evaluator._FaultPosition,
        real_operation: str,
    ) -> None:
        values = point.model_dump()
        observed.append(
            "|".join(
                (
                    values["point_kind"],
                    values["phase"],
                    values["substage"],
                    _packet2c_repair_coordinate_text(point.coordinates),
                    position,
                    real_operation,
                )
            )
        )

    monkeypatch.setattr(evaluator, "_failure_point_barrier", observe)
    with G2OptimizerEvaluatorContext() as context:
        evaluate_checkpointed_adjoint(
            context,
            _packet2c_adjoint_request(tmp_path / "repair2-r18-successful-points"),
        )
    return tuple(observed)


def _packet2c_require_frozen_keyset(
    actual_keys: tuple[str, ...],
    expected_count: int,
    expected_digest: str,
) -> None:
    assert len(actual_keys) == expected_count
    assert len(set(actual_keys)) == expected_count
    assert _packet2c_key_digest(actual_keys) == expected_digest


def test_packet2c_repair2_r18_actual_parameter_membership_and_meta_mutants(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    live_successful_points = _packet2c_observe_successful_point_keys(tmp_path, monkeypatch)
    successful_point_ordinals = _packet2c_parametrize_range_values(
        test_packet2c_repair_r6_successful_point_matrix,
        "point_ordinal",
    )
    actual_sets = (
        (
            tuple(
                f"{case.role}|{case.substage}|{case.position}|{case.failure_kind}"
                for case in _P2C_WRITER_CASES
            ),
            _P2C_LITERAL_WRITER_KEYS,
            360,
            "add1c0537bfd98c2785e575d3bf5290a361bbf3c550d6a572b0cc71b963d719b",
        ),
        (
            tuple(
                f"{case.stage}|{case.position}|{case.failure_kind}"
                for case in _P2C_QUALIFICATION_CASES
            ),
            _P2C_LITERAL_QUALIFICATION_KEYS,
            108,
            "ef0ace45d2409a0a4b48a40c948116d3911bec4f712cc762226b7c1b5a516a99",
        ),
        (
            tuple(
                f"nonwriter|{case.instance}|{case.position}|{case.failure_kind}"
                for case in _P2C_LIFECYCLE_CASES
            )
            + tuple(
                f"accepted_writer|{case.substage}|{case.position}|{case.failure_kind}"
                for case in _P2C_WRITER_CASES
                if case.role == "accepted"
            ),
            _P2C_LITERAL_LIFECYCLE_KEYS,
            204,
            "458093f14c4450a07da9ec8921bb0dab9e010fda453f9472b48d016ac8611fc0",
        ),
        (
            tuple(f"{case.point}|{case.component}|{case.attack}" for case in _P2C_RACE_CASES),
            _P2C_LITERAL_RACE_KEYS,
            38,
            "11bea4f2e766ed0591f0f5e54041edc6284f91957f621bcc1685be3569efab8c",
        ),
        (
            tuple(
                f"{case.stage}|{case.position}|{case.failure_kind}"
                for case in _P2C_SEGMENT_ADOPTION_CASES
            ),
            _P2C_LITERAL_SEGMENT_ADOPTION_KEYS,
            24,
            "0537a913eba6e951a49008211bb9dbf5faebbf24eba114762e88f97c205af1dd",
        ),
        (
            _packet2c_descriptor_parameter_keys(),
            _P2C_LITERAL_DESCRIPTOR_KEYS,
            15,
            "91e18e0a9b4f112bef3b5fc771293f26e6e5241983afb6f4761ed6507429ff19",
        ),
        (
            tuple(live_successful_points[ordinal] for ordinal in successful_point_ordinals),
            _P2C_LITERAL_SUCCESSFUL_POINT_KEYS,
            274,
            "ca455a84722f5706636a8feabb3f4d98e76e8417e0fb5aaaf52b9c88e2923a10",
        ),
    )
    for actual_keys, literal_keys, expected_count, expected_digest in actual_sets:
        _packet2c_require_frozen_keyset(actual_keys, expected_count, expected_digest)
        _packet2c_require_frozen_keyset(literal_keys, expected_count, expected_digest)
        assert actual_keys == literal_keys
        mutants = (
            actual_keys[:-1],
            (*actual_keys[:-1], actual_keys[0]),
            (f"relabeled|{actual_keys[0]}", *actual_keys[1:]),
        )
        for mutant in mutants:
            with pytest.raises(AssertionError):
                _packet2c_require_frozen_keyset(mutant, expected_count, expected_digest)
        changed_digest = ("0" if expected_digest[0] != "0" else "1") + expected_digest[1:]
        with pytest.raises(AssertionError):
            _packet2c_require_frozen_keyset(actual_keys, expected_count, changed_digest)

        literal_mutant = (f"literal-mutant|{literal_keys[0]}", *literal_keys[1:])
        with pytest.raises(AssertionError):
            assert actual_keys == literal_mutant

    descriptor_keys, _, descriptor_count, descriptor_digest = actual_sets[5]
    decorator_membership_mutant = (
        *descriptor_keys[:-1],
        "real_close|alternate|post_close_oserror",
    )
    with pytest.raises(AssertionError):
        _packet2c_require_frozen_keyset(
            decorator_membership_mutant,
            descriptor_count,
            descriptor_digest,
        )
    ordinal_mutants = (
        (*successful_point_ordinals[:-1], successful_point_ordinals[0]),
        (
            successful_point_ordinals[1],
            successful_point_ordinals[0],
            *successful_point_ordinals[2:],
        ),
        (
            *successful_point_ordinals[:-1],
            successful_point_ordinals[1],
        ),
    )
    for ordinal_mutant in ordinal_mutants:
        with pytest.raises(AssertionError):
            assert tuple(live_successful_points[ordinal] for ordinal in ordinal_mutant) == (
                _P2C_LITERAL_SUCCESSFUL_POINT_KEYS
            )
    module_source = inspect.getsource(sys.modules[__name__])
    for requirement in range(12, 20):
        assert f"test_packet2c_repair2_r{requirement}_" in module_source
    for redfirst_name in (
        "gap_cleanup_is_invalid",
        "relabelled_lifecycle_is_invalid",
        "manifestless_raw_digest_mismatch_rejected",
        "qualification_enters_public_boundary",
        "oracle_inventories_extra_artifacts",
        "matrix_detects_deliberate_descriptor_leak",
        "actual_parameter_drop_duplicate_is_detected",
        "false_positive_mutant_family_is_live",
    ):
        assert f"test_packet2c_repair2_redfirst_{redfirst_name}" in module_source


def _packet2c_require_mutant_membership(
    actual_ids: tuple[str, ...],
    literal_ids: tuple[str, ...],
) -> None:
    assert len(actual_ids) == len(set(actual_ids)) == 162
    assert len(literal_ids) == len(set(literal_ids)) == 162
    assert tuple(sorted(actual_ids)) == tuple(sorted(literal_ids))


def test_packet2c_repair2_r19_all_named_mutant_rows_have_unique_live_bindings() -> None:
    actual_ids = (
        *_P2C_R1_MUTANTS,
        *_P2C_R2_MUTANTS,
        *_P2C_R3_MUTANTS,
        *_P2C_R4_MUTANTS,
        *_P2C_R5_MUTANTS,
        *_P2C_R6_AUDIT_MUTANTS,
        *_P2C_R6_STRUCTURED_NOTE_MUTANTS,
        *_P2C_R6_ALIAS_MUTANTS,
        *_P2C_R6_POINT_MUTANTS,
        *_P2C_R6_RESOURCE_MUTANTS,
        *_P2C_R7_MUTANTS,
        *_P2C_R8_MUTANTS,
        *_P2C_R9_MUTANTS,
        *_P2C_R10_MUTANTS,
    )
    literal_ids = tuple(line.split("|", 1)[0] for line in _P2C_LITERAL_MUTANT_ORACLE)
    _packet2c_require_mutant_membership(actual_ids, literal_ids)
    assert _packet2c_key_digest(_P2C_LITERAL_MUTANT_ORACLE) == (
        "8e480e8db983de7158a17bc1824e6be029b747f7494c522d5dc016b364c9edac"
    )

    families = (
        (_P2C_R1_MUTANTS, test_packet2c_repair_mutant_r1_public_adjoint_writer),
        (_P2C_R2_MUTANTS, test_packet2c_repair_mutant_r2_real_atomic_operation_log),
        (_P2C_R3_MUTANTS, test_packet2c_repair_mutant_r3_descriptor_oracle),
        (_P2C_R4_MUTANTS, test_packet2c_repair_mutant_r4_public_qualification),
        (_P2C_R5_MUTANTS, test_packet2c_repair_mutant_r5_public_lifecycle),
        (_P2C_R6_AUDIT_MUTANTS, test_packet2c_repair_mutant_r6_audit_loader),
        (
            _P2C_R6_STRUCTURED_NOTE_MUTANTS,
            test_packet2c_repair_mutant_r6_structured_failure_note,
        ),
        (
            _P2C_R6_ALIAS_MUTANTS,
            test_packet2c_repair_mutant_r6_structured_alias_cleanup,
        ),
        (_P2C_R6_POINT_MUTANTS, test_packet2c_repair_mutant_r6_point_oracle),
        (
            _P2C_R6_RESOURCE_MUTANTS,
            test_packet2c_repair_mutant_r6_structured_resource_cleanup,
        ),
        (_P2C_R7_MUTANTS, test_packet2c_repair_mutant_r7_descriptor_cleanup),
        (_P2C_R8_MUTANTS, test_packet2c_repair_mutant_r8_public_component_race),
        (_P2C_R9_MUTANTS, test_packet2c_repair_mutant_r9_audit_to_geometry),
        (_P2C_R10_MUTANTS, test_packet2c_repair_mutant_r10_static_and_dup),
    )
    bound_ids = tuple(mutant_id for family, _ in families for mutant_id in family)
    assert bound_ids == actual_ids
    for family, test_object in families:
        source = inspect.getsource(test_object)
        assert "mutant_id" in source
        assert "assert" in source
        assert family

    actual_mutants = (
        (*actual_ids[:-1], actual_ids[0]),
        (f"relabeled-{actual_ids[0]}", *actual_ids[1:]),
    )
    literal_mutant = (f"literal-{literal_ids[0]}", *literal_ids[1:])
    for actual_mutant in actual_mutants:
        with pytest.raises(AssertionError):
            _packet2c_require_mutant_membership(actual_mutant, literal_ids)
    with pytest.raises(AssertionError):
        _packet2c_require_mutant_membership(actual_ids, literal_mutant)


def test_packet2c_repair2_redfirst_gap_cleanup_is_invalid(tmp_path: Path) -> None:
    case = _P2CLifecycleCase(
        instance="checkpoint_unlink_first",
        position="before",
        failure_kind="process_exit",
    )
    root = tmp_path / "redfirst-gap"
    spawn = multiprocessing.get_context("spawn")
    receive, send = spawn.Pipe(duplex=False)
    process = spawn.Process(
        target=_packet2c_lifecycle_exit_child,
        args=(case.model_dump_json(), str(root), send),
    )
    process.start()
    assert process.pid is not None
    send.close()
    assert receive.poll(20.0)
    token = _packet2c_receive_abrupt_token(receive, "lifecycle", process.pid)
    assert isinstance(token, _P2CLifecycleAbruptToken)
    assert (token.instance, token.position) == ("checkpoint_unlink_first", "before")
    process.join(20.0)
    assert process.exitcode == 85
    _packet2c_assert_child_descriptor_namespace_reaped(process.pid)
    receive.close()
    process.close()
    (root / "segment-checkpoints" / "state-00000002.c16").unlink()
    observed = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(observed, G2ScratchAuditInvalid), (
        "P+D+M+R[0,4] was typed as precleanup instead of invalid"
    )


def test_packet2c_repair2_redfirst_relabelled_lifecycle_is_invalid(tmp_path: Path) -> None:
    root = tmp_path / "redfirst-lifecycle-relabel"
    observed = _packet2c_retained_failure_root(root)
    failure_path = root / "adjoint-failure.json"
    failure = evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(
        _packet2c_read_now(root, "adjoint-failure.json"), strict=True
    )
    relabelled_forensics = failure.failure_forensics.model_copy(
        update={"lifecycle_state": "accepted_only"}
    )
    relabelled = failure.model_copy(update={"failure_forensics": relabelled_forensics})
    failure_path.write_bytes(relabelled.model_dump_json().encode("utf-8"))
    audited = audit_g2_scratch(G2ScratchAuditRequest(request_kind="scratch_audit", root=root))
    assert isinstance(audited, G2ScratchAuditInvalid), (
        f"lifecycle relabel remained authoritative: {observed.failure_forensics.lifecycle_state}"
    )


def test_packet2c_repair2_redfirst_manifestless_raw_digest_mismatch_rejected(
    tmp_path: Path,
) -> None:
    root = tmp_path / "redfirst-manifestless-digest"
    case = _P2CWriterCase(
        role="raw",
        substage="parent_fsync",
        position="after",
        failure_kind="oserror",
    )
    with pytest.raises(OSError):
        _packet2c_writer_attempt(root, case)
    failure = evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(
        _packet2c_read_now(root, "adjoint-failure.json"), strict=True
    )
    assert failure.failure_forensics.manifest is None
    assert failure.failure_forensics.raw_metadata
    original = failure.failure_forensics.raw_metadata[0]
    changed_sha = ("0" if original.sha256[0] != "0" else "1") + original.sha256[1:]
    changed = original.model_copy(update={"sha256": changed_sha})
    forensics = failure.failure_forensics.model_copy(update={"raw_metadata": (changed,)})
    mutated = failure.model_copy(update={"failure_forensics": forensics})
    with pytest.raises(
        ValidationError,
        match="failure raw artifact differs from scheduled metadata",
    ):
        evaluator._G2_ADJOINT_FAILURE_ADAPTER.validate_json(mutated.model_dump_json(), strict=True)


def test_packet2c_repair2_redfirst_qualification_enters_public_boundary(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class PublicBoundarySentinel(RuntimeError):
        pass

    def reject_public_entry(*args: object, **kwargs: object) -> None:
        del args, kwargs
        raise PublicBoundarySentinel("qualification reached public evaluator")

    monkeypatch.setattr(sys.modules[__name__], "evaluate_checkpointed_adjoint", reject_public_entry)
    case = _P2CQualificationCase(
        stage="requested_parent_fsync",
        position="before",
        failure_kind="oserror",
    )
    with pytest.raises(PublicBoundarySentinel, match="reached public evaluator"):
        _packet2c_qualification_attempt(tmp_path / "redfirst-public", case)


def test_packet2c_repair2_redfirst_oracle_inventories_extra_artifacts() -> None:
    source = inspect.getsource(_P2CRetainedAnchor)
    assert "os.scandir(" in source, "sampled raw oracle never inventories extra artifacts"


def test_packet2c_repair2_redfirst_matrix_detects_deliberate_descriptor_leak() -> None:
    source = inspect.getsource(_packet2c_live_fd_set) + inspect.getsource(
        _packet2c_shared_descriptor_harness
    )
    assert "/proc/self/fd" in source, "qualification matrix has no exhaustive fd baseline"
    assert "EBADF" in source, "qualification matrix never proves every owned fd is closed"


def test_packet2c_repair2_redfirst_actual_parameter_drop_duplicate_is_detected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    dropped_and_duplicated = (_P2C_WRITER_CASES[0], *_P2C_WRITER_CASES[2:], _P2C_WRITER_CASES[0])
    assert len(dropped_and_duplicated) == len(_P2C_WRITER_CASES)
    monkeypatch.setattr(
        sys.modules[__name__],
        "_P2C_WRITER_CASES",
        dropped_and_duplicated,
    )
    with pytest.raises(AssertionError, match="actual writer parameter source changed"):
        test_packet2c_repair_r11_exact_matrix_key_digests()


@pytest.mark.parametrize(
    ("family", "test_object", "forbidden_fragment"),
    (
        ("R2", _packet2c_real_atomic_operation_log, "except Exception"),
        ("R4", test_packet2c_repair_mutant_r4_public_qualification, "mutant_id in"),
        ("R6", test_packet2c_repair_mutant_r6_point_oracle, "mutated = list(observed)"),
        ("R8", test_packet2c_repair_mutant_r8_public_component_race, "mutated = list(observed)"),
        ("R10", test_packet2c_repair_mutant_r10_static_and_dup, "source.count"),
        ("R11", test_packet2c_repair_r11_selected_node_and_mutant_oracle, "in module_source"),
    ),
)
def test_packet2c_repair2_redfirst_false_positive_mutant_family_is_live(
    family: str,
    test_object: Callable[..., None],
    forbidden_fragment: str,
) -> None:
    source = inspect.getsource(test_object)
    assert forbidden_fragment not in source, f"{family} representative remains self-oracled"
