from __future__ import annotations

import os
import stat
import sys
import weakref
from hashlib import sha256
from inspect import signature
from math import ceil, sqrt
from pathlib import Path, PurePosixPath
from types import TracebackType
from typing import Literal, cast

import numpy as np
from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from ns_persistence.g2_optimizer_models import (
    G2AcceptedAdjointEnvelope,
    G2AcceptedAdjointPayload,
    G2AdjointCapability,
    G2AdjointFailure,
    G2AdjointFailurePhase,
    G2AdjointFailureProgress,
    G2AliasReleaseOrigin,
    G2AllocationEvidence,
    G2AtomicCleanupSecondary,
    G2AtomicWriterCleanupEnclosure,
    G2CalibrationAdjointRequest,
    G2CalibrationAdjointResult,
    G2CheckpointCoordinates,
    G2CheckpointIoCleanupEnclosure,
    G2CheckpointManifest,
    G2CheckpointPolicy,
    G2CheckpointSchedule,
    G2ComputationCleanupEnclosure,
    G2ComputationFailurePoint,
    G2ComputationSubstage,
    G2DescriptorCleanupSecondary,
    G2DescriptorCloseOrigin,
    G2DeterministicAdjointFailure,
    G2EventPrefix,
    G2FailureCoordinates,
    G2FailureForensics,
    G2FailureLifecycleState,
    G2FailurePoint,
    G2FailurePosition,
    G2FailureRecordAtomicWriteFailure,
    G2FailureRecordPreparationWriteFailure,
    G2FinalizationCleanupEnclosure,
    G2FinalizationFailurePoint,
    G2FinalizationSubstage,
    G2ForensicDirectoryArtifact,
    G2ForensicFileArtifact,
    G2ForwardStepCoordinates,
    G2FullAliasSpan,
    G2JobCallLedger,
    G2LifecycleCleanupEnclosure,
    G2LifecycleFailurePoint,
    G2LiveAliasCleanupSecondary,
    G2ObjectiveAdjointRequest,
    G2ObjectiveAdjointResult,
    G2ObjectiveEvaluationRecord,
    G2OperationalAdjointFailure,
    G2PartialOperationTrace,
    G2PerCallOperationTrace,
    G2PrecleanupAdjointRecord,
    G2ProductionCheckpointPolicy,
    G2RawCheckpointMetadata,
    G2RecordLifecycleInstance,
    G2RegenerationStepCoordinates,
    G2ResourceCleanupFailurePoint,
    G2ReverseStepCoordinates,
    G2ReverseStepDigest,
    G2ScratchAuditAccepted,
    G2ScratchAuditAcceptedAndPrecleanup,
    G2ScratchAuditFailure,
    G2ScratchAuditInvalid,
    G2ScratchAuditPrecleanup,
    G2ScratchAuditRequest,
    G2ScratchAuditResult,
    G2ScratchEvidence,
    G2SecondaryFailurePoint,
    G2SegmentCoordinates,
    G2SegmentEndpointCoordinates,
    G2SegmentReleaseCoordinates,
    G2SetupCleanupEnclosure,
    G2SetupFailurePoint,
    G2SetupSubstage,
    G2SingletonCoordinates,
    G2SliceAliasSpan,
    G2StateOnlyRequest,
    G2StateOnlyResult,
    G2StateTangentRequest,
    G2StateTangentResult,
    G2StorageEvidence,
    G2TransformEvidence,
    G2WriterFailurePoint,
)
from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArtifactPath,
    BinaryContent,
    EvidenceArray,
    FourierFieldByteLength,
    FourierVelocityField,
    G2AliasChunkOrdinal,
    G2AllocationCount,
    G2BufferByteOffset,
    G2BufferSliceByteLength,
    G2CheckpointOrdinal,
    G2CheckpointStride,
    G2ComparisonByteCount,
    G2DiskByteCount,
    G2HistoricalByteCount,
    G2MemoryAddress,
    G2OptimizerScratchDirectory,
    G2OptimizerStructureTolerance,
    G2ScratchComponentIndex,
    G2ScratchDeviceId,
    G2ScratchInode,
    G2SegmentOrdinal,
    G2TransformCount,
    GatePassedFlag,
    GridSize,
    ImmutableFourierField,
    IntegrationStepCount,
    MeasuredEnstrophy,
    NonblankText,
    PhysicalVelocityField,
    Sha256Digest,
    StepIndex,
    VelocityShape,
    freeze_optimizer_fourier_field,
)

COMPLEX_DTYPE = np.dtype("<c16")
G2_EVALUATOR_STRUCTURE_TOLERANCE: G2OptimizerStructureTolerance = 1.0e-12
type _CallKind = Literal["state_only", "state_tangent", "checkpointed_adjoint"]
type _AdjointFinalizationStage = Literal[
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
]
type _AllocationRole = Literal[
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
type _ScratchIdentity = tuple[G2ScratchDeviceId, G2ScratchInode]
type _FileDescriptor = int
type _AddressInterval = tuple[G2MemoryAddress, G2MemoryAddress]
type _ArrayRole = Literal[
    "accepted_state",
    "current_tangent",
    "accepted_initial_replay",
    "checkpoint_load",
    "regenerated_state",
    "current_covector",
    "terminal_state_reload",
]
type _OutputRole = Literal[
    "accepted_initial_state_output",
    "accepted_initial_tangent_output",
    "terminal_state_output",
    "terminal_tangent_output",
    "terminal_covector_output",
    "initial_covector_output",
]
type _BackingRole = _ArrayRole | _OutputRole | Literal["comparison_chunk", "raw_checkpoint_file"]
type _AliasRole = Literal[
    "checkpoint_write_full",
    "checkpoint_write_slice",
    "checkpoint_read_full",
    "checkpoint_read_slice",
    "checkpoint_compare_expected_full",
    "checkpoint_compare_expected_slice",
    "checkpoint_compare_buffer_full",
    "checkpoint_compare_buffer_slice",
]
type _FaultPosition = Literal["before", "after"]
type _WriterRole = Literal["raw", "manifest", "precleanup", "accepted", "failure_record"]
type _WriterSubstage = Literal[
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
type _PathWalkStage = Literal[
    "initial_parent",
    "first_revalidation",
    "second_revalidation",
    "audit",
]
type _DescriptorRole = Literal[
    "ancestor",
    "requested_parent",
    "scratch_root",
    "qualification_directory",
    "segment_directory",
    "operation_parent",
    "payload_file",
    "audit_ancestor",
    "audit_root",
    "audit_child",
]

_HISTORY_ARRAY_ROLES: tuple[_ArrayRole, ...] = (
    "accepted_state",
    "accepted_initial_replay",
    "checkpoint_load",
    "regenerated_state",
)
_OUTPUT_ROLES: tuple[_OutputRole, ...] = (
    "accepted_initial_state_output",
    "accepted_initial_tangent_output",
    "terminal_state_output",
    "terminal_tangent_output",
    "terminal_covector_output",
    "initial_covector_output",
)


class _BackingToken:
    __slots__ = ()


class _AliasToken:
    __slots__ = ()


class _ContextGeneration:
    __slots__ = ()


class _CallIdentity:
    __slots__ = ()


class _CleanRegistryReceipt:
    __slots__ = ()


class _ComparisonBuffer(bytearray):
    __slots__ = ("__weakref__",)


class _CallBinding(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    context_generation: _ContextGeneration
    call_identity: _CallIdentity
    call_kind: _CallKind


class _ReceiptBinding(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    receipt: _CleanRegistryReceipt
    call: _CallBinding


class _PendingCapabilityBinding(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    receipt: _ReceiptBinding
    capability: G2AdjointCapability


class _CapabilityBinding(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    call: _CallBinding
    payload_sha256: Sha256Digest
    file_sha256: Sha256Digest


class _RegistryConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    call_kind: _CallKind
    field_shape: VelocityShape
    field_bytes: FourierFieldByteLength
    comparison_chunk_bytes: G2ComparisonByteCount


class _RegisteredBacking(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    role: _BackingRole
    owner: object
    byte_length: G2HistoricalByteCount
    interval: _AddressInterval | None
    contributes_history: GatePassedFlag
    content_sha256: Sha256Digest | None
    raw_path: ArtifactPath | None


class _RegisteredAlias(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    role: _AliasRole
    parent_backing_token: _BackingToken
    full_alias_token: _AliasToken | None = None
    ultimate_owner: object
    view: memoryview
    byte_length: G2BufferSliceByteLength
    interval: _AddressInterval
    call: _CallBinding


class _PendingStateOutputs(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    accepted_initial: ImmutableFourierField
    accepted_initial_token: _BackingToken
    terminal: ImmutableFourierField
    terminal_token: _BackingToken


class _PendingTangentOutputs(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    accepted_initial_state: ImmutableFourierField
    accepted_initial_state_token: _BackingToken
    accepted_initial_tangent: ImmutableFourierField
    accepted_initial_tangent_token: _BackingToken
    terminal_state: ImmutableFourierField
    terminal_state_token: _BackingToken
    terminal_tangent: ImmutableFourierField
    terminal_tangent_token: _BackingToken


class _PendingAdjointOutputs(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    terminal_state: ImmutableFourierField
    terminal_state_token: _BackingToken
    terminal_covector: ImmutableFourierField
    terminal_covector_token: _BackingToken
    initial_covector: ImmutableFourierField
    initial_covector_token: _BackingToken


def _array_interval(array: EvidenceArray) -> _AddressInterval:
    lower, upper = np.lib.array_utils.byte_bounds(array)
    return int(lower), int(upper)


def _memoryview_owner(view: memoryview) -> object:
    owner = view.obj
    while isinstance(owner, memoryview):
        owner = owner.obj
    return owner


class _LiveBackingRegistry:
    def __init__(
        self,
        configuration: _RegistryConfiguration,
        context: G2OptimizerEvaluatorContext,
        call: _CallBinding,
    ) -> None:
        self.configuration = configuration
        self._context = context
        self._call = call
        self._records: dict[_BackingToken, _RegisteredBacking] = {}
        self._aliases: dict[_AliasToken, _RegisteredAlias] = {}
        self._seen_arrays: list[tuple[weakref.ReferenceType[FourierVelocityField], _ArrayRole]] = []
        self._active = False
        self._maximum_live_accepted_states = 0
        self._maximum_live_comparison_buffers = 0
        self._maximum_live_comparison_bytes = 0
        self._maximum_live_historical_bytes = 0
        self._maximum_live_physical_bytes = 0
        self._maximum_raw_file_count = 0
        self._maximum_raw_disk_bytes = 0
        self._prepared_output_roles: tuple[_OutputRole, ...] | None = None
        self._terminal_overlap_observations = 0
        self._failure_tracker: _FailurePointTracker | None = None
        self._alias_release_ordinal = 0
        self._alias_chunk_ordinals: dict[_AliasToken, G2AliasChunkOrdinal] = {}

    def bind_failure_tracker(self, tracker: _FailurePointTracker) -> None:
        if self._failure_tracker is not None:
            raise RuntimeError("live registry failure tracker is already bound")
        self._failure_tracker = tracker

    def __enter__(self) -> _LiveBackingRegistry:
        if self._active:
            raise RuntimeError("live-backing registry is already active")
        self._active = True
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc, traceback
        try:
            if exc_type is None:
                if self._records or self._aliases:
                    raise RuntimeError(
                        "live-backing registry exited with retained internal entries"
                    )
                if (
                    self.configuration.call_kind == "checkpointed_adjoint"
                    and self._terminal_overlap_observations != 1
                ):
                    raise RuntimeError(
                        "checkpointed adjoint did not observe exactly one terminal overlap"
                    )
                self._context._accept_clean_registry_exit(self._call)
        finally:
            self._aliases.clear()
            self._records.clear()
            self._seen_arrays.clear()
            self._prepared_output_roles = None
            self._alias_chunk_ordinals.clear()
            self._active = False

    @property
    def cardinality(self) -> G2AllocationCount:
        return len(self._records)

    @property
    def alias_cardinality(self) -> G2AllocationCount:
        return len(self._aliases)

    def register_array(
        self,
        role: _ArrayRole,
        array: FourierVelocityField,
    ) -> _BackingToken:
        self._require_active()
        self._require_owning_field(array)
        self._require_semantic_role(array, role)
        interval = _array_interval(array)
        self._require_disjoint(interval, None)
        token = _BackingToken()
        self._records[token] = _RegisteredBacking(
            role=role,
            owner=array,
            byte_length=array.nbytes,
            interval=interval,
            contributes_history=role in _HISTORY_ARRAY_ROLES,
            content_sha256=None,
            raw_path=None,
        )
        observed = weakref.ref(array)
        self._context._observe_array(observed)
        self._seen_arrays.append((observed, role))
        self._observe_high_water()
        return token

    def replace_array(
        self,
        token: _BackingToken,
        array: FourierVelocityField,
    ) -> None:
        record = self._record(token)
        if record.role not in ("accepted_state", "current_tangent", "current_covector"):
            raise ValueError("only current working arrays may be replaced")
        self._require_owning_field(array)
        interval = _array_interval(array)
        self._require_disjoint(interval, token)
        role: _ArrayRole
        if record.role == "accepted_state":
            role = "accepted_state"
        elif record.role == "current_tangent":
            role = "current_tangent"
        else:
            role = "current_covector"
        self._require_semantic_role(array, role)
        self._records[token] = _RegisteredBacking(
            role=role,
            owner=array,
            byte_length=array.nbytes,
            interval=interval,
            contributes_history=record.contributes_history,
            content_sha256=None,
            raw_path=None,
        )
        observed = weakref.ref(array)
        self._context._observe_array(observed)
        self._seen_arrays.append((observed, role))
        self._observe_high_water()

    def register_comparison(self, buffer: _ComparisonBuffer) -> _BackingToken:
        self._require_active()
        if type(buffer) is not _ComparisonBuffer:
            raise ValueError("comparison buffer must use the observable private exporter")
        if len(buffer) != self.configuration.comparison_chunk_bytes:
            raise ValueError("comparison buffer length differs from the frozen chunk")
        if any(record.role == "comparison_chunk" for record in self._records.values()):
            raise ValueError("only one comparison buffer may be registered")
        alias = np.frombuffer(buffer, dtype=np.uint8)
        interval = _array_interval(alias)
        self._require_disjoint(interval, None)
        token = _BackingToken()
        self._records[token] = _RegisteredBacking(
            role="comparison_chunk",
            owner=buffer,
            byte_length=len(buffer),
            interval=interval,
            contributes_history=True,
            content_sha256=None,
            raw_path=None,
        )
        self._context._observe_io_object(weakref.ref(buffer))
        self._observe_high_water()
        return token

    def register_output(
        self,
        role: _OutputRole,
        snapshot: ImmutableFourierField,
    ) -> _BackingToken:
        self._require_active()
        if role not in _OUTPUT_ROLES:
            raise ValueError("unregistered output transfer role")
        content = snapshot.to_bytes()
        if len(content) != self.configuration.field_bytes:
            raise ValueError("output snapshot length differs from one field")
        if any(record.role == role for record in self._records.values()):
            raise ValueError("output transfer role is already registered")
        if any(record.owner is content for record in self._records.values()):
            raise ValueError("one immutable backing cannot serve multiple output roles")
        token = _BackingToken()
        self._records[token] = _RegisteredBacking(
            role=role,
            owner=content,
            byte_length=len(content),
            interval=None,
            contributes_history=False,
            content_sha256=sha256(content).hexdigest(),
            raw_path=None,
        )
        self._observe_high_water()
        return token

    def register_raw_checkpoint(self, path: ArtifactPath) -> _BackingToken:
        self._require_active()
        if any(record.raw_path == path for record in self._records.values()):
            raise ValueError("raw checkpoint path is already registered")
        token = _BackingToken()
        self._records[token] = _RegisteredBacking(
            role="raw_checkpoint_file",
            owner=path,
            byte_length=self.configuration.field_bytes,
            interval=None,
            contributes_history=False,
            content_sha256=None,
            raw_path=path,
        )
        self._observe_high_water()
        return token

    def release(self, token: _BackingToken) -> None:
        self._record(token)
        del self._records[token]

    def open_full_alias(
        self,
        parent_token: _BackingToken,
        role: _AliasRole,
        owner: object,
    ) -> _AliasLease:
        parent = self._record(parent_token)
        self._require_full_alias_parent(parent, role, owner)
        if not isinstance(owner, (np.ndarray, _ComparisonBuffer)):
            raise TypeError("registered full I/O alias owner has the wrong backing type")
        if any(
            alias.parent_backing_token is parent_token and alias.full_alias_token is None
            for alias in self._aliases.values()
        ):
            raise ValueError("one backing cannot have simultaneous full I/O aliases")
        try:
            view = memoryview(owner).cast("B")
            interval = _array_interval(np.frombuffer(view, dtype=np.uint8))
        except (BufferError, TypeError, ValueError) as error:
            raise ValueError("registered full I/O alias must be contiguous") from error
        if (
            parent.interval is None
            or _memoryview_owner(view) is not parent.owner
            or view.nbytes != parent.byte_length
            or interval != parent.interval
        ):
            raise ValueError("full I/O alias does not cover its exact registered backing")
        token = _AliasToken()
        self._aliases[token] = _RegisteredAlias(
            role=role,
            parent_backing_token=parent_token,
            full_alias_token=None,
            ultimate_owner=parent.owner,
            view=view,
            byte_length=view.nbytes,
            interval=interval,
            call=self._call,
        )
        if len(self._aliases) == 1:
            self._alias_release_ordinal = 0
        self._alias_chunk_ordinals[token] = 0
        self._context._observe_io_object(weakref.ref(view))
        return _AliasLease(self, token)

    def open_slice_alias(
        self,
        full_token: _AliasToken,
        role: _AliasRole,
        offset: G2BufferByteOffset,
        byte_length: G2BufferSliceByteLength,
    ) -> _AliasLease:
        full = self._alias_record(full_token)
        expected_role = self._slice_role(full.role)
        if role != expected_role or full.full_alias_token is not None:
            raise ValueError("slice I/O alias has the wrong full-alias role")
        if any(alias.full_alias_token is full_token for alias in self._aliases.values()):
            raise ValueError("one full alias cannot have simultaneous current slices")
        upper = offset + byte_length
        if offset < 0 or byte_length <= 0 or upper > full.byte_length:
            raise ValueError("slice I/O alias is outside its full registered alias")
        view = full.view[offset:upper]
        interval = _array_interval(np.frombuffer(view, dtype=np.uint8))
        expected_interval = (full.interval[0] + offset, full.interval[0] + upper)
        if (
            _memoryview_owner(view) is not full.ultimate_owner
            or view.nbytes != byte_length
            or interval != expected_interval
        ):
            raise ValueError("slice I/O alias differs from its exact requested span")
        token = _AliasToken()
        self._aliases[token] = _RegisteredAlias(
            role=role,
            parent_backing_token=full.parent_backing_token,
            full_alias_token=full_token,
            ultimate_owner=full.ultimate_owner,
            view=view,
            byte_length=view.nbytes,
            interval=interval,
            call=self._call,
        )
        self._alias_chunk_ordinals[token] = self._alias_chunk_ordinals.get(full_token, 0)
        self._alias_chunk_ordinals[full_token] = self._alias_chunk_ordinals[token] + 1
        self._context._observe_io_object(weakref.ref(view))
        return _AliasLease(self, token)

    def require_exact_alias(
        self,
        token: _AliasToken,
        role: _AliasRole,
        view: memoryview,
    ) -> None:
        record = self._alias_record(token)
        if (
            record.role != role
            or record.view is not view
            or record.call.context_generation is not self._call.context_generation
            or record.call.call_identity is not self._call.call_identity
            or record.call.call_kind != self._call.call_kind
        ):
            raise ValueError("I/O alias is not the exact live registry-managed view")

    def release_alias(
        self,
        token: _AliasToken,
        primary: BaseException | None = None,
    ) -> None:
        record = self._alias_record(token)
        if record.full_alias_token is None and any(
            alias.full_alias_token is token for alias in self._aliases.values()
        ):
            raise ValueError("full I/O alias still owns a current slice")
        full = (
            record
            if record.full_alias_token is None
            else self._alias_record(record.full_alias_token)
        )
        offset = record.interval[0] - full.interval[0]
        if record.full_alias_token is None:
            span: G2FullAliasSpan | G2SliceAliasSpan = G2FullAliasSpan(
                span_kind="full",
                byte_offset=0,
                byte_length=record.byte_length,
            )
        else:
            comparison_role: Literal["read_buffer", "observed_buffer", "expected_state"] | None = (
                None
            )
            if record.role == "checkpoint_compare_buffer_slice":
                comparison_role = (
                    "read_buffer"
                    if self._alias_chunk_ordinals[token] % 2 == 0
                    else "observed_buffer"
                )
            elif record.role == "checkpoint_compare_expected_slice":
                comparison_role = "expected_state"
            span = G2SliceAliasSpan(
                span_kind="slice",
                chunk_ordinal=self._alias_chunk_ordinals[token],
                byte_offset=offset,
                byte_length=record.byte_length,
                comparison_role=comparison_role,
            )
        operation: Literal[
            "registered_checkpoint_write",
            "registered_checkpoint_read",
            "registered_checkpoint_compare",
        ]
        if record.role.startswith("checkpoint_write_"):
            operation = "registered_checkpoint_write"
        elif record.role.startswith("checkpoint_read_"):
            operation = "registered_checkpoint_read"
        else:
            operation = "registered_checkpoint_compare"
        current = primary
        release_points: tuple[
            Literal[
                "release_barrier_before",
                "registry_release",
                "release_barrier_after",
            ],
            ...,
        ] = ("release_barrier_before", "registry_release", "release_barrier_after")
        for release_point in release_points:
            origin = G2AliasReleaseOrigin(
                cleanup_kind="alias_release",
                alias_role=record.role,
                enclosing_operation=operation,
                release_point=release_point,
                release_ordinal=self._alias_release_ordinal,
                span=span,
            )
            try:
                if release_point == "registry_release":
                    del self._aliases[token]
                    self._alias_chunk_ordinals.pop(token, None)
                else:
                    _alias_release_barrier(record.role, release_point, token)
            except BaseException as error:
                if self._failure_tracker is not None:
                    self._failure_tracker.alias_cleanup_failure(
                        origin,
                        error,
                        current is not None,
                    )
                if current is None:
                    current = error
                else:
                    _append_secondary_failure(current, f"{record.role} {release_point}", error)
        self._alias_release_ordinal += 1
        if current is not None and primary is None:
            raise current

    def require_terminal_physical_overlap(
        self,
        reload_token: _BackingToken,
        output_token: _BackingToken,
    ) -> None:
        if self.configuration.call_kind != "checkpointed_adjoint":
            raise ValueError("terminal overlap belongs only to checkpointed adjoint calls")
        if self._terminal_overlap_observations != 0:
            raise ValueError("terminal physical overlap was already observed")
        reload_record = self._record(reload_token)
        output_record = self._record(output_token)
        field_bytes = self.configuration.field_bytes
        if (
            reload_record.role != "terminal_state_reload"
            or output_record.role != "terminal_state_output"
            or reload_record.owner is output_record.owner
            or reload_record.byte_length != field_bytes
            or output_record.byte_length != field_bytes
            or reload_record.raw_path is not None
            or output_record.raw_path is not None
            or any(
                alias.parent_backing_token in (reload_token, output_token)
                for alias in self._aliases.values()
            )
        ):
            raise ValueError("terminal reload/output records do not form the exact live overlap")
        unique_owners = {id(reload_record.owner), id(output_record.owner)}
        if len(unique_owners) != 2 or (
            reload_record.byte_length + output_record.byte_length != 2 * field_bytes
        ):
            raise ValueError("terminal reload/output physical overlap is not exactly two fields")
        _terminal_physical_overlap_observer(self, reload_token, output_token)
        self._terminal_overlap_observations += 1

    def raw_path(self, token: _BackingToken) -> ArtifactPath:
        record = self._record(token)
        if record.role != "raw_checkpoint_file" or record.raw_path is None:
            raise ValueError("raw checkpoint token has the wrong semantic role")
        return record.raw_path

    def require_no_segment_history(self) -> None:
        if any(
            record.role in ("checkpoint_load", "regenerated_state")
            for record in self._records.values()
        ):
            raise ValueError("a prior reverse segment remains registered")

    def prepare_output_transfers(self, expected: tuple[_OutputRole, ...]) -> None:
        if self._prepared_output_roles is not None:
            raise ValueError("output transfers were already prepared")
        observed = tuple(
            sorted(record.role for record in self._records.values() if record.role in _OUTPUT_ROLES)
        )
        if observed != tuple(sorted(expected)) or len(set(expected)) != len(expected):
            raise ValueError("registered output transfer set is not exact")
        self._prepared_output_roles = expected

    def transfer_output(
        self,
        token: _BackingToken,
        role: _OutputRole,
        snapshot: ImmutableFourierField,
    ) -> None:
        if self._prepared_output_roles is None or role not in self._prepared_output_roles:
            raise ValueError("output transfer was not prepared")
        record = self._record(token)
        content = snapshot.to_bytes()
        if (
            record.role != role
            or record.owner is not content
            or record.byte_length != len(content)
            or record.content_sha256 != sha256(content).hexdigest()
        ):
            raise ValueError("output transfer does not bind its exact immutable snapshot")
        del self._records[token]
        self._prepared_output_roles = tuple(
            expected_role for expected_role in self._prepared_output_roles if expected_role != role
        )

    def require_transfers_complete_and_empty(self) -> None:
        if self._prepared_output_roles != () or self._records:
            raise ValueError("registry did not release every backing and output transfer")

    def storage_evidence(self, schedule: G2CheckpointSchedule) -> G2StorageEvidence:
        if (
            self._maximum_raw_file_count != schedule.checkpoint_count
            or self._maximum_raw_disk_bytes != schedule.checkpoint_disk_bytes
        ):
            raise ValueError("registered raw checkpoint storage differs from its schedule")
        return G2StorageEvidence(
            field_bytes=schedule.field_bytes,
            comparison_chunk_bytes=schedule.comparison_chunk_bytes,
            checkpoint_file_count=self._maximum_raw_file_count,
            checkpoint_disk_bytes=self._maximum_raw_disk_bytes,
            maximum_live_accepted_states=self._maximum_live_accepted_states,
            maximum_live_comparison_buffers=self._maximum_live_comparison_buffers,
            maximum_live_comparison_bytes=self._maximum_live_comparison_bytes,
            maximum_live_historical_bytes=self._maximum_live_historical_bytes,
            historical_ceiling_bytes=schedule.historical_ceiling_bytes,
        )

    def _record(self, token: _BackingToken) -> _RegisteredBacking:
        self._require_active()
        try:
            return self._records[token]
        except KeyError as error:
            raise ValueError("backing token is stale or foreign") from error

    def _alias_record(self, token: _AliasToken) -> _RegisteredAlias:
        self._require_active()
        try:
            return self._aliases[token]
        except KeyError as error:
            raise ValueError("I/O alias token is stale or foreign") from error

    def _require_active(self) -> None:
        if not self._active:
            raise RuntimeError("live-backing registry is not active")

    def _require_owning_field(self, array: FourierVelocityField) -> None:
        expected = self.configuration
        if (
            not isinstance(array, np.ndarray)
            or isinstance(array, np.memmap)
            or array.shape != expected.field_shape
            or array.dtype.str != COMPLEX_DTYPE.str
            or not array.flags.c_contiguous
            or not array.flags.owndata
            or array.base is not None
            or array.nbytes != expected.field_bytes
        ):
            raise ValueError("registered Fourier field must be an exact owning one-field array")

    def _require_semantic_role(
        self,
        array: FourierVelocityField,
        role: _ArrayRole,
    ) -> None:
        live_history: list[tuple[weakref.ReferenceType[FourierVelocityField], _ArrayRole]] = []
        for observed, observed_role in self._seen_arrays:
            owner = observed()
            if owner is None:
                continue
            live_history.append((observed, observed_role))
            if owner is array and observed_role != role:
                raise ValueError("registered array cannot be relabeled across semantic roles")
        self._seen_arrays = live_history

    def _require_full_alias_parent(
        self,
        parent: _RegisteredBacking,
        role: _AliasRole,
        owner: object,
    ) -> None:
        allowed = False
        if role == "checkpoint_write_full":
            allowed = parent.role == "accepted_state" and isinstance(owner, np.ndarray)
        elif role == "checkpoint_read_full":
            allowed = parent.role in ("checkpoint_load", "terminal_state_reload") and isinstance(
                owner, np.ndarray
            )
        elif role == "checkpoint_compare_expected_full":
            allowed = parent.role in (
                "accepted_state",
                "accepted_initial_replay",
                "checkpoint_load",
                "regenerated_state",
            ) and isinstance(owner, np.ndarray)
        elif role == "checkpoint_compare_buffer_full":
            allowed = parent.role == "comparison_chunk" and type(owner) is _ComparisonBuffer
        if not allowed or parent.owner is not owner or parent.interval is None:
            raise ValueError("full I/O alias has the wrong parent backing or semantic role")

    def _slice_role(self, full_role: _AliasRole) -> _AliasRole:
        if full_role == "checkpoint_write_full":
            return "checkpoint_write_slice"
        if full_role == "checkpoint_read_full":
            return "checkpoint_read_slice"
        if full_role == "checkpoint_compare_expected_full":
            return "checkpoint_compare_expected_slice"
        if full_role == "checkpoint_compare_buffer_full":
            return "checkpoint_compare_buffer_slice"
        raise ValueError("only a full I/O alias can create a current slice")

    def _require_disjoint(
        self,
        interval: _AddressInterval,
        replacing: _BackingToken | None,
    ) -> None:
        for token, record in self._records.items():
            if token is replacing or record.interval is None:
                continue
            if max(interval[0], record.interval[0]) < min(interval[1], record.interval[1]):
                raise ValueError("registered backing spans overlap")

    def _observe_high_water(self) -> None:
        history = [record for record in self._records.values() if record.contributes_history]
        history_arrays = [record for record in history if record.role != "comparison_chunk"]
        comparisons = [
            record for record in self._records.values() if record.role == "comparison_chunk"
        ]
        physical_by_owner: dict[int, _RegisteredBacking] = {}
        for record in self._records.values():
            if record.role != "raw_checkpoint_file":
                physical_by_owner.setdefault(id(record.owner), record)
        raw = [record for record in self._records.values() if record.role == "raw_checkpoint_file"]
        self._maximum_live_accepted_states = max(
            self._maximum_live_accepted_states,
            len(history_arrays),
        )
        self._maximum_live_comparison_buffers = max(
            self._maximum_live_comparison_buffers,
            len(comparisons),
        )
        self._maximum_live_comparison_bytes = max(
            self._maximum_live_comparison_bytes,
            sum(record.byte_length for record in comparisons),
        )
        self._maximum_live_historical_bytes = max(
            self._maximum_live_historical_bytes,
            sum(record.byte_length for record in history),
        )
        self._maximum_live_physical_bytes = max(
            self._maximum_live_physical_bytes,
            sum(record.byte_length for record in physical_by_owner.values()),
        )
        self._maximum_raw_file_count = max(self._maximum_raw_file_count, len(raw))
        self._maximum_raw_disk_bytes = max(
            self._maximum_raw_disk_bytes,
            sum(record.byte_length for record in raw),
        )


class _AliasLease:
    __slots__ = ("_closed", "_registry", "_token")

    def __init__(self, registry: _LiveBackingRegistry, token: _AliasToken) -> None:
        self._registry = registry
        self._token = token
        self._closed = False

    def __enter__(self) -> _AliasLease:
        if self._closed:
            raise RuntimeError("I/O alias lease is already closed")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, traceback
        try:
            self.close(exc)
        except BaseException as cleanup_error:
            if exc is None:
                raise
            exc.add_note(f"I/O alias cleanup failed: {cleanup_error}")

    @property
    def view(self) -> memoryview:
        record = self._registry._alias_record(self._token)
        return record.view

    @property
    def token(self) -> _AliasToken:
        return self._token

    def slice(
        self,
        role: _AliasRole,
        offset: G2BufferByteOffset,
        byte_length: G2BufferSliceByteLength,
    ) -> _AliasLease:
        if self._closed:
            raise RuntimeError("I/O alias lease is already closed")
        return self._registry.open_slice_alias(self._token, role, offset, byte_length)

    def require_exact(self, role: _AliasRole, view: memoryview) -> None:
        self._registry.require_exact_alias(self._token, role, view)

    def close(self, primary: BaseException | None = None) -> None:
        if self._closed:
            raise ValueError("I/O alias lease is already closed")
        self._registry.release_alias(self._token, primary)
        self._closed = True


def _terminal_physical_overlap_observer(
    registry: _LiveBackingRegistry,
    reload_token: _BackingToken,
    output_token: _BackingToken,
) -> None:
    del registry, reload_token, output_token


def _adjoint_finalization_barrier(stage: _AdjointFinalizationStage) -> None:
    del stage


def _registered_full_alias_observer(alias: _AliasLease) -> None:
    record = alias._registry._alias_record(alias.token)
    alias.require_exact(record.role, record.view)


def _registered_alias_pair_observer(full: _AliasLease, current: _AliasLease) -> None:
    full_record = full._registry._alias_record(full.token)
    current_record = current._registry._alias_record(current.token)
    if (
        full._registry is not current._registry
        or current_record.full_alias_token is not full.token
        or current_record.parent_backing_token is not full_record.parent_backing_token
    ):
        raise ValueError("current I/O alias is not bound to its exact full alias")
    full.require_exact(full_record.role, full_record.view)
    current.require_exact(current_record.role, current_record.view)


class _CheckpointWriteAuthority:
    __slots__ = ("_path", "_raw_token", "_registry", "_state_token", "_used")

    def __init__(
        self,
        registry: _LiveBackingRegistry,
        raw_token: _BackingToken,
        state_token: _BackingToken,
        path: ArtifactPath,
    ) -> None:
        self._registry = registry
        self._raw_token = raw_token
        self._state_token = state_token
        self._path = path
        self._used = False

    def open_alias(
        self,
        path: ArtifactPath,
        field: FourierVelocityField,
    ) -> _AliasLease:
        if self._used:
            raise ValueError("checkpoint writer authority is already consumed")
        if path != self._path or self._registry.raw_path(self._raw_token) != path:
            raise ValueError("checkpoint writer path differs from its registered raw token")
        alias = self._registry.open_full_alias(
            self._state_token,
            "checkpoint_write_full",
            field,
        )
        self._used = True
        return alias


class _CheckpointReadAuthority:
    __slots__ = ("_path", "_raw_token", "_registry", "_target_token", "_used")

    def __init__(
        self,
        registry: _LiveBackingRegistry,
        raw_token: _BackingToken,
        target_token: _BackingToken,
        path: ArtifactPath,
    ) -> None:
        self._registry = registry
        self._raw_token = raw_token
        self._target_token = target_token
        self._path = path
        self._used = False

    def open_alias(
        self,
        path: ArtifactPath,
        target: FourierVelocityField,
    ) -> _AliasLease:
        if self._used:
            raise ValueError("checkpoint reader authority is already consumed")
        if path != self._path or self._registry.raw_path(self._raw_token) != path:
            raise ValueError("checkpoint reader path differs from its registered raw token")
        alias = self._registry.open_full_alias(
            self._target_token,
            "checkpoint_read_full",
            target,
        )
        self._used = True
        return alias


class _CheckpointCompareAuthority:
    __slots__ = (
        "_comparison_token",
        "_expected_token",
        "_path",
        "_raw_token",
        "_registry",
        "_used",
    )

    def __init__(
        self,
        registry: _LiveBackingRegistry,
        raw_token: _BackingToken,
        expected_token: _BackingToken,
        comparison_token: _BackingToken,
        path: ArtifactPath,
    ) -> None:
        self._registry = registry
        self._raw_token = raw_token
        self._expected_token = expected_token
        self._comparison_token = comparison_token
        self._path = path
        self._used = False

    def open_aliases(self, path: ArtifactPath) -> _CheckpointComparisonAliases:
        if self._used:
            raise ValueError("checkpoint comparison authority is already consumed")
        if path != self._path or self._registry.raw_path(self._raw_token) != path:
            raise ValueError("checkpoint comparison path differs from its registered raw token")
        expected = self._registry._record(self._expected_token)
        comparison = self._registry._record(self._comparison_token)
        expected_alias = self._registry.open_full_alias(
            self._expected_token,
            "checkpoint_compare_expected_full",
            expected.owner,
        )
        try:
            comparison_alias = self._registry.open_full_alias(
                self._comparison_token,
                "checkpoint_compare_buffer_full",
                comparison.owner,
            )
        except BaseException as error:
            try:
                expected_alias.close()
            except BaseException as cleanup_error:
                error.add_note(f"I/O alias cleanup failed: {cleanup_error}")
            raise
        self._used = True
        return _CheckpointComparisonAliases(expected_alias, comparison_alias)


class _CheckpointComparisonAliases:
    __slots__ = ("comparison", "expected")

    def __init__(self, expected: _AliasLease, comparison: _AliasLease) -> None:
        self.expected = expected
        self.comparison = comparison

    def __enter__(self) -> _CheckpointComparisonAliases:
        self.expected.__enter__()
        self.comparison.__enter__()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, traceback
        cleanup_errors: list[BaseException] = []
        for lease in (self.comparison, self.expected):
            try:
                lease.close()
            except BaseException as cleanup_error:
                cleanup_errors.append(cleanup_error)
        if exc is not None:
            for secondary_error in cleanup_errors:
                exc.add_note(f"I/O alias cleanup failed: {secondary_error}")
        elif cleanup_errors:
            for secondary_error in cleanup_errors[1:]:
                cleanup_errors[0].add_note(f"I/O alias cleanup failed: {secondary_error}")
            raise cleanup_errors[0]


def _canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=COMPLEX_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def _field_digest(field: FourierVelocityField) -> Sha256Digest:
    return sha256(memoryview(field).cast("B")).hexdigest()


class _MutableOperationTrace:
    def __init__(self, call_kind: _CallKind) -> None:
        self.call_kind = call_kind
        self.events: list[str] = ["call_consumed"]
        self.forward_fft = 0
        self.inverse_fft = 0
        self.forward_steps = 0
        self.regenerated_steps = 0
        self.reverse_steps = 0
        self.segment_left: StepIndex | None = None
        self.segment_right: StepIndex | None = None
        self.reverse_step: StepIndex | None = None
        self.allocations: dict[str, int] = {
            "accepted_state": 0,
            "checkpoint_load": 0,
            "regenerated_state": 0,
            "comparison_chunk": 0,
            "terminal_state_snapshot": 0,
            "terminal_tangent_snapshot": 0,
            "accepted_initial_replay": 0,
            "initial_adjoint_covector_snapshot": 0,
            "raw_checkpoint_file": 0,
        }

    def event(self, name: NonblankText) -> None:
        self.events.append(name)

    def allocate(self, role: _AllocationRole) -> None:
        self.allocations[role] += 1
        self.events.append(f"allocate:{role}")

    def partial(self) -> G2PartialOperationTrace:
        events = tuple(self.events)
        prefix_sha256 = sha256(
            G2EventPrefix(events=events).model_dump_json().encode("utf-8")
        ).hexdigest()
        return G2PartialOperationTrace(
            call_kind="checkpointed_adjoint",
            events=events,
            event_prefix_sha256=prefix_sha256,
            forward_fft=self.forward_fft,
            inverse_fft=self.inverse_fft,
            forward_steps=self.forward_steps,
            regenerated_steps=self.regenerated_steps,
            reverse_steps=self.reverse_steps,
            allocations=G2AllocationEvidence.model_validate(self.allocations, strict=True),
        )

    def failure_progress(self) -> G2AdjointFailureProgress:
        return G2AdjointFailureProgress(
            forward_step=self.forward_steps,
            segment_left=self.segment_left,
            segment_right=self.segment_right,
            reverse_step=self.reverse_step,
        )

    def result(
        self,
        expected_forward: G2TransformCount,
        expected_inverse: G2TransformCount,
    ) -> G2PerCallOperationTrace:
        return G2PerCallOperationTrace(
            call_kind=self.call_kind,
            events=tuple(self.events),
            forward_steps=self.forward_steps,
            regenerated_steps=self.regenerated_steps,
            reverse_steps=self.reverse_steps,
            transforms=G2TransformEvidence(
                expected_forward_fft=expected_forward,
                observed_forward_fft=self.forward_fft,
                expected_inverse_fft=expected_inverse,
                observed_inverse_fft=self.inverse_fft,
                expected_total_fft=expected_forward + expected_inverse,
                observed_total_fft=self.forward_fft + self.inverse_fft,
            ),
            allocations=G2AllocationEvidence.model_validate(self.allocations, strict=True),
        )


class _CountingSpectralOperators(SpectralOperators):
    def __init__(self, config: FixedStepIntegrationConfig, trace: _MutableOperationTrace) -> None:
        super().__init__(config)
        self._trace = trace

    def forward(self, velocity: PhysicalVelocityField) -> FourierVelocityField:
        self._trace.forward_fft += 1
        self._trace.event("fft:forward")
        return super().forward(velocity)

    def inverse_real(self, velocity_hat: FourierVelocityField) -> PhysicalVelocityField:
        self._trace.inverse_fft += 1
        self._trace.event("fft:inverse")
        return super().inverse_real(velocity_hat)

    def structural_inverse(
        self,
        velocity_hat: FourierVelocityField,
    ) -> tuple[PhysicalVelocityField, PhysicalVelocityField]:
        self._validate_shape(velocity_hat)
        self._trace.inverse_fft += 1
        self._trace.event("fft:inverse")
        transformed = np.fft.ifftn(velocity_hat, axes=(-3, -2, -1)) * self.grid_size**3
        return (
            np.asarray(transformed.real, dtype=np.float64),
            np.asarray(transformed.imag, dtype=np.float64),
        )


class _CountingIntegrator(FixedStepIntegratingFactorRK4):
    operators: _CountingSpectralOperators

    def __init__(
        self,
        request: G2StateOnlyRequest
        | G2StateTangentRequest
        | G2ObjectiveAdjointRequest
        | G2CalibrationAdjointRequest,
        trace: _MutableOperationTrace,
        failure_tracker: _FailurePointTracker | None = None,
    ) -> None:
        config = request.trajectory_context.integration_config
        super().__init__(config)
        if failure_tracker is None:
            self.operators = _CountingSpectralOperators(config, trace)
        else:
            with failure_tracker.setup(
                "operator_construction",
                "_CountingSpectralOperators",
            ):
                self.operators = _CountingSpectralOperators(config, trace)


def _require_structure(
    operators: _CountingSpectralOperators,
    field: FourierVelocityField,
    tolerance: G2OptimizerStructureTolerance,
) -> None:
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(field)
    if divergence_numerator / max(divergence_denominator, 1.0e-30) > tolerance:
        raise ValueError("optimizer evaluator field is not divergence-free")
    physical_real, physical_imaginary = operators.structural_inverse(field)
    hermitian_relative = float(np.max(np.abs(physical_imaginary))) / max(
        float(np.max(np.abs(physical_real))),
        1.0e-30,
    )
    if hermitian_relative > tolerance:
        raise ValueError("optimizer evaluator field is not Hermitian within relative tolerance")
    if memoryview(np.ascontiguousarray(field[:, 0, 0, 0], dtype=COMPLEX_DTYPE)).cast(
        "B"
    ) != memoryview(np.zeros(3, dtype=COMPLEX_DTYPE)).cast("B"):
        raise ValueError("optimizer evaluator field mean is not exact positive-zero")
    outside = np.ascontiguousarray(field[:, ~operators.dealias_mask], dtype=COMPLEX_DTYPE)
    if memoryview(outside).cast("B") != memoryview(np.zeros_like(outside)).cast("B"):
        raise ValueError("optimizer evaluator field has coefficients outside the strict mask")


def _direct_enstrophy(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> MeasuredEnstrophy:
    curl = operators.curl_hat(field)
    return 0.5 * operators.energy_inner_product(curl, curl)


def _scratch_fault_barrier(stage: NonblankText, position: _FaultPosition) -> None:
    del stage, position


def _scratch_component_barrier(
    stage: _PathWalkStage,
    component_index: G2ScratchComponentIndex,
    component: NonblankText,
    identity: _ScratchIdentity,
) -> _ScratchIdentity:
    del stage, component_index, component
    return identity


def _atomic_writer_barrier(
    role: _WriterRole,
    substage: _WriterSubstage,
    position: _FaultPosition,
    file_fd: _FileDescriptor | None,
) -> None:
    del role, substage, position, file_fd


def _descriptor_close_barrier(
    role: _DescriptorRole,
    file_fd: _FileDescriptor,
    position: _FaultPosition,
) -> None:
    del role, file_fd, position


def _descriptor_adoption_barrier(
    role: _DescriptorRole,
    file_fd: _FileDescriptor,
    position: _FaultPosition,
) -> None:
    del role, file_fd, position


def _alias_release_barrier(
    role: _AliasRole,
    release_point: Literal[
        "release_barrier_before",
        "registry_release",
        "release_barrier_after",
    ],
    token: _AliasToken,
) -> None:
    del role, release_point, token


def _failure_record_preparation_barrier(
    substage: Literal[
        "forensics_snapshot",
        "failure_model_construction",
        "canonical_serialization",
        "strict_writer_preflight",
    ],
    position: _FaultPosition,
) -> None:
    del substage, position


def _failure_point_barrier(
    point: G2FailurePoint,
    position: _FaultPosition,
    real_operation: NonblankText,
) -> None:
    del point, position, real_operation


_G2_FAILURE_POINT_ADAPTER: TypeAdapter[G2FailurePoint] = TypeAdapter(G2FailurePoint)


def _failure_point_at(
    point: G2FailurePoint,
    position: G2FailurePosition,
) -> G2FailurePoint:
    payload = point.model_dump()
    payload["position"] = position
    return _G2_FAILURE_POINT_ADAPTER.validate_python(payload, strict=True)


class _TrackedOperation:
    def __init__(
        self,
        tracker: _FailurePointTracker,
        point: G2FailurePoint,
        real_operation: NonblankText,
    ) -> None:
        self._tracker = tracker
        self._before = _failure_point_at(point, "before")
        self._real_operation = real_operation

    def __enter__(self) -> None:
        self._tracker.current = self._before
        _failure_point_barrier(self._before, "before", self._real_operation)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc, traceback
        if exc_type is not None:
            if self._tracker.same_occurrence(self._tracker.current, self._before):
                self._tracker.current = _failure_point_at(self._before, "during")
            return
        after = _failure_point_at(self._before, "after")
        self._tracker.current = after
        _failure_point_barrier(after, "after", self._real_operation)


class _FailurePointTracker:
    def __init__(
        self,
        context: G2OptimizerEvaluatorContext,
        trace: _MutableOperationTrace,
        schedule: G2CheckpointSchedule,
    ) -> None:
        self.context = context
        self.trace = trace
        self.schedule = schedule
        self.phase: G2AdjointFailurePhase = "scratch_preflight"
        self.current: G2FailurePoint | None = None
        self.raw_metadata: list[G2RawCheckpointMetadata] = []
        self.manifest: G2CheckpointManifest | None = None
        self.secondary_failures: list[G2SecondaryFailurePoint] = []
        self._descriptor_close_occurrence: tuple[object, ...] | None = None
        self._descriptor_close_ordinal = 0
        self.lifecycle_body_started = False

    @staticmethod
    def same_occurrence(
        left: G2FailurePoint | None,
        right: G2FailurePoint,
    ) -> GatePassedFlag:
        if left is None or type(left) is not type(right):
            return False
        left_payload = left.model_dump()
        right_payload = right.model_dump()
        left_payload.pop("position", None)
        right_payload.pop("position", None)
        return left_payload == right_payload

    def operation(
        self,
        point: G2FailurePoint,
        real_operation: NonblankText,
    ) -> _TrackedOperation:
        return _TrackedOperation(self, point, real_operation)

    def singleton(self) -> G2SingletonCoordinates:
        return G2SingletonCoordinates(coordinate_kind="singleton")

    def checkpoint(self, step_index: StepIndex) -> G2CheckpointCoordinates:
        try:
            ordinal = self.schedule.indices.index(step_index)
        except ValueError as error:
            raise ValueError("checkpoint step is not scheduled") from error
        return G2CheckpointCoordinates(
            coordinate_kind="checkpoint",
            checkpoint_ordinal=ordinal,
            step_index=step_index,
        )

    def segment(
        self,
        ordinal: G2SegmentOrdinal,
        left: StepIndex,
        right: StepIndex,
    ) -> G2SegmentCoordinates:
        return G2SegmentCoordinates(
            coordinate_kind="segment",
            segment_ordinal=ordinal,
            segment_left=left,
            segment_right=right,
        )

    def computation(
        self,
        substage: G2ComputationSubstage,
        coordinates: G2FailureCoordinates,
        real_operation: NonblankText,
    ) -> _TrackedOperation:
        point = G2ComputationFailurePoint(
            point_kind="computation",
            phase=self.phase,
            substage=substage,
            position="before",
            last_completed_event_index=len(self.trace.events) - 1,
            last_completed_event=self.trace.events[-1],
            coordinates=coordinates,
        )
        return self.operation(point, real_operation)

    def setup(
        self,
        substage: G2SetupSubstage,
        real_operation: NonblankText,
    ) -> _TrackedOperation:
        point = G2SetupFailurePoint(
            point_kind="setup",
            phase="scratch_preflight",
            substage=substage,
            position="before",
            coordinates=self.singleton(),
        )
        return self.operation(point, real_operation)

    def finalization(
        self,
        substage: G2FinalizationSubstage,
        coordinates: G2FailureCoordinates,
        real_operation: NonblankText,
    ) -> _TrackedOperation:
        point = G2FinalizationFailurePoint(
            point_kind="finalization",
            phase="cleanup",
            substage=substage,
            position="before",
            coordinates=coordinates,
        )
        return self.operation(point, real_operation)

    def writer_point(
        self,
        role: _WriterRole,
        substage: _WriterSubstage,
        position: _FaultPosition,
        coordinates: G2FailureCoordinates,
    ) -> None:
        if isinstance(self.current, G2ResourceCleanupFailurePoint):
            return
        if role == "failure_record" or substage in ("cleanup_unlink", "cleanup_fsync"):
            return
        if role not in ("raw", "manifest", "precleanup", "accepted"):
            raise ValueError("failure-record writer is not a serializable primary point")
        point = G2WriterFailurePoint(
            point_kind="writer",
            phase=self.phase,
            role=role,
            substage=cast(
                Literal[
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
                ],
                substage,
            ),
            position=position,
            coordinates=coordinates,
        )
        self.current = point

    def lifecycle_point(
        self,
        instance: G2RecordLifecycleInstance,
        position: _FaultPosition,
        coordinates: G2FailureCoordinates,
    ) -> None:
        self.lifecycle_body_started = False
        self.current = G2LifecycleFailurePoint(
            point_kind="lifecycle",
            phase=self.phase,
            instance=instance,
            position=position,
            coordinates=coordinates,
        )

    def mark_current_during(self) -> None:
        if self.current is not None and self.current.position == "before":
            self.current = _failure_point_at(self.current, "during")

    def mark_lifecycle_body_started(self) -> None:
        if not isinstance(self.current, G2LifecycleFailurePoint):
            raise RuntimeError("lifecycle body started without a lifecycle point")
        self.lifecycle_body_started = True

    def mark_lifecycle_failure_during(self) -> None:
        if self.lifecycle_body_started and isinstance(self.current, G2LifecycleFailurePoint):
            self.current = _failure_point_at(self.current, "during")
        self.lifecycle_body_started = False

    def descriptor_cleanup_failure(
        self,
        role: _DescriptorRole,
        identity: _ScratchIdentity,
        close_point: Literal[
            "ownership_validation",
            "close_barrier_before",
            "os_close",
            "ebadf_validation",
            "close_barrier_after",
        ],
        error: BaseException,
        has_primary: GatePassedFlag,
    ) -> None:
        enclosing_point = self.current
        if enclosing_point is None:
            return
        occurrence = (
            type(enclosing_point).__name__,
            tuple(
                sorted(
                    (key, repr(value))
                    for key, value in enclosing_point.model_dump().items()
                    if key != "position"
                )
            ),
        )
        if occurrence != self._descriptor_close_occurrence:
            self._descriptor_close_occurrence = occurrence
            self._descriptor_close_ordinal = 0
        origin = G2DescriptorCloseOrigin(
            cleanup_kind="descriptor_close",
            descriptor_role=role,
            device=identity[0],
            inode=identity[1],
            close_ordinal=self._descriptor_close_ordinal,
            close_point=close_point,
        )
        self._descriptor_close_ordinal += 1
        if isinstance(enclosing_point, G2ResourceCleanupFailurePoint):
            self.secondary_failures.append(
                G2DescriptorCleanupSecondary(
                    secondary_kind="descriptor_close",
                    origin=origin,
                    exception_kind=type(error).__name__,
                    message=_failure_message(error),
                )
            )
            return
        if isinstance(enclosing_point, G2WriterFailurePoint):
            enclosure: (
                G2AtomicWriterCleanupEnclosure
                | G2LifecycleCleanupEnclosure
                | G2SetupCleanupEnclosure
                | G2ComputationCleanupEnclosure
                | G2FinalizationCleanupEnclosure
            ) = G2AtomicWriterCleanupEnclosure(
                enclosing_kind="atomic_writer",
                role=enclosing_point.role,
                substage=enclosing_point.substage,
            )
        elif isinstance(enclosing_point, G2LifecycleFailurePoint):
            enclosure = G2LifecycleCleanupEnclosure(
                enclosing_kind="lifecycle",
                instance=enclosing_point.instance,
            )
        elif isinstance(enclosing_point, G2SetupFailurePoint):
            enclosure = G2SetupCleanupEnclosure(
                enclosing_kind="setup",
                substage=enclosing_point.substage,
            )
        elif isinstance(enclosing_point, G2ComputationFailurePoint):
            enclosure = G2ComputationCleanupEnclosure(
                enclosing_kind="computation",
                substage=enclosing_point.substage,
            )
        else:
            enclosure = G2FinalizationCleanupEnclosure(
                enclosing_kind="finalization",
                substage=enclosing_point.substage,
            )
        if has_primary:
            self.secondary_failures.append(
                G2DescriptorCleanupSecondary(
                    secondary_kind="descriptor_close",
                    origin=origin,
                    exception_kind=type(error).__name__,
                    message=_failure_message(error),
                )
            )
            return
        self.current = G2ResourceCleanupFailurePoint(
            point_kind="resource_cleanup",
            phase=self.phase,
            position="during",
            enclosing=enclosure,
            origin=origin,
            coordinates=enclosing_point.coordinates,
        )

    def atomic_cleanup_failure(
        self,
        role: _WriterRole,
        substage: Literal["cleanup_unlink", "cleanup_fsync"],
        position: G2FailurePosition,
        error: BaseException,
    ) -> None:
        self.secondary_failures.append(
            G2AtomicCleanupSecondary(
                secondary_kind="atomic_cleanup",
                role=role,
                substage=substage,
                position=position,
                exception_kind=type(error).__name__,
                message=_failure_message(error),
            )
        )

    def alias_cleanup_failure(
        self,
        origin: G2AliasReleaseOrigin,
        error: BaseException,
        has_primary: GatePassedFlag,
    ) -> None:
        enclosing_point = self.current
        if enclosing_point is None:
            return
        if isinstance(enclosing_point, G2ResourceCleanupFailurePoint):
            self.secondary_failures.append(
                G2LiveAliasCleanupSecondary(
                    secondary_kind="live_alias",
                    origin=origin,
                    exception_kind=type(error).__name__,
                    message=_failure_message(error),
                )
            )
            return
        operation = origin.enclosing_operation
        writer_substage: Literal["write_first", "write_middle", "write_final"] | None = None
        if operation == "registered_checkpoint_write" and origin.alias_role.endswith("_slice"):
            if not isinstance(enclosing_point, G2WriterFailurePoint):
                raise RuntimeError("write-slice cleanup lacks its writer substage")
            if enclosing_point.substage not in (
                "write_first",
                "write_middle",
                "write_final",
            ):
                raise RuntimeError("write-slice cleanup has no chunk writer substage")
            writer_substage = cast(
                Literal["write_first", "write_middle", "write_final"],
                enclosing_point.substage,
            )
        enclosure = G2CheckpointIoCleanupEnclosure(
            enclosing_kind="checkpoint_io",
            operation=operation,
            writer_substage=writer_substage,
        )
        if has_primary:
            self.secondary_failures.append(
                G2LiveAliasCleanupSecondary(
                    secondary_kind="live_alias",
                    origin=origin,
                    exception_kind=type(error).__name__,
                    message=_failure_message(error),
                )
            )
            return
        self.current = G2ResourceCleanupFailurePoint(
            point_kind="resource_cleanup",
            phase=self.phase,
            position="during",
            enclosing=enclosure,
            origin=origin,
            coordinates=enclosing_point.coordinates,
        )


class _TrackedRegistryContext:
    def __init__(
        self,
        context: G2OptimizerEvaluatorContext,
        configuration: _RegistryConfiguration,
        tracker: _FailurePointTracker,
    ) -> None:
        self._context = context
        self._configuration = configuration
        self._tracker = tracker
        self._registry: _LiveBackingRegistry | None = None

    def __enter__(self) -> _LiveBackingRegistry:
        with self._tracker.setup(
            "registry_entry",
            "context.backing_registry+_LiveBackingRegistry.__enter__",
        ):
            registry = self._context.backing_registry(self._configuration)
            self._registry = registry
            entered = registry.__enter__()
            entered.bind_failure_tracker(self._tracker)
            return entered

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        registry = self._registry
        if registry is None:
            raise RuntimeError("tracked registry context was never entered")
        if exc_type is not None:
            registry.__exit__(exc_type, exc, traceback)
            return
        with self._tracker.finalization(
            "registry_exit",
            self._tracker.singleton(),
            "_LiveBackingRegistry.__exit__",
        ):
            registry.__exit__(None, None, None)


def _append_secondary_failure(
    primary: BaseException,
    action: NonblankText,
    secondary: BaseException,
) -> None:
    primary.add_note(f"secondary cleanup failure at {action}: {_failure_message(secondary)}")


def _secondary_failure_notes(error: BaseException) -> tuple[NonblankText, ...]:
    try:
        return tuple(error.__notes__)
    except AttributeError:
        return ()


class _DescriptorRegistry:
    def __init__(self) -> None:
        self._owned: list[tuple[_DescriptorRole, _FileDescriptor, _ScratchIdentity]] = []
        self._failure_tracker: _FailurePointTracker | None = None

    def bind_failure_tracker(self, tracker: _FailurePointTracker) -> None:
        if self._failure_tracker is not None:
            raise RuntimeError("descriptor failure tracker is already bound")
        self._failure_tracker = tracker

    def adopt(self, role: _DescriptorRole, file_fd: _FileDescriptor) -> _FileDescriptor:
        _descriptor_adoption_barrier(role, file_fd, "before")
        self._owned = [entry for entry in self._owned if self._descriptor_is_live(entry[1])]
        if any(owned_fd == file_fd for _, owned_fd, _ in self._owned):
            raise RuntimeError("filesystem descriptor is already owned")
        observed = os.fstat(file_fd)
        entry = (role, file_fd, (observed.st_dev, observed.st_ino))
        self._owned.append(entry)
        try:
            _descriptor_adoption_barrier(role, file_fd, "after")
        except BaseException:
            self._owned.remove(entry)
            raise
        return file_fd

    @staticmethod
    def _descriptor_is_live(file_fd: _FileDescriptor) -> GatePassedFlag:
        try:
            os.fstat(file_fd)
        except OSError:
            return False
        return True

    def duplicate_owned(self, source_fd: _FileDescriptor) -> _FileDescriptor:
        self._owned = [entry for entry in self._owned if self._descriptor_is_live(entry[1])]
        matches = [entry for entry in self._owned if entry[1] == source_fd]
        if len(matches) != 1 or matches[0][0] not in ("scratch_root", "segment_directory"):
            raise ValueError("only one retained scratch directory descriptor may be duplicated")
        source_identity = matches[0][2]
        duplicate_fd = os.dup(source_fd)
        try:
            adopted_fd = self.adopt("operation_parent", duplicate_fd)
        except BaseException as error:
            try:
                os.close(duplicate_fd)
            except BaseException as close_error:
                _append_secondary_failure(error, "unowned duplicate close", close_error)
            else:
                try:
                    os.fstat(duplicate_fd)
                except OSError:
                    pass
                else:
                    _append_secondary_failure(
                        error,
                        "unowned duplicate EBADF validation",
                        RuntimeError("failed duplicate remained open after adoption failure"),
                    )
            raise
        if (
            os.fstat(adopted_fd).st_dev,
            os.fstat(adopted_fd).st_ino,
        ) != source_identity or os.get_inheritable(adopted_fd):
            duplicate_close_error = self.close(adopted_fd)
            if duplicate_close_error is not None:
                raise duplicate_close_error
            raise OSError("operation descriptor is not an exact noninheritable duplicate")
        return adopted_fd

    def close(
        self,
        file_fd: _FileDescriptor,
        primary: BaseException | None = None,
    ) -> BaseException | None:
        matches = [entry for entry in self._owned if entry[1] == file_fd]
        if len(matches) != 1:
            failure = RuntimeError("filesystem descriptor is not owned exactly once")
            if primary is not None:
                _append_secondary_failure(primary, "descriptor ownership", failure)
                return primary
            return failure
        role, _, _ = matches[0]
        identity = matches[0][2]
        self._owned.remove(matches[0])
        current = primary
        try:
            _descriptor_close_barrier(role, file_fd, "before")
        except BaseException as error:
            if self._failure_tracker is not None:
                self._failure_tracker.descriptor_cleanup_failure(
                    role,
                    identity,
                    "close_barrier_before",
                    error,
                    current is not None,
                )
            if current is None:
                current = error
            else:
                _append_secondary_failure(current, f"{role} before close", error)
        try:
            os.close(file_fd)
        except BaseException as error:
            if self._failure_tracker is not None:
                self._failure_tracker.descriptor_cleanup_failure(
                    role,
                    identity,
                    "os_close",
                    error,
                    current is not None,
                )
            if current is None:
                current = error
            else:
                _append_secondary_failure(current, f"{role} close", error)
        else:
            try:
                os.fstat(file_fd)
            except OSError:
                pass
            else:
                failure = RuntimeError("closed filesystem descriptor remains live")
                if self._failure_tracker is not None:
                    self._failure_tracker.descriptor_cleanup_failure(
                        role,
                        identity,
                        "ebadf_validation",
                        failure,
                        current is not None,
                    )
                if current is None:
                    current = failure
                else:
                    _append_secondary_failure(current, f"{role} EBADF check", failure)
            try:
                _descriptor_close_barrier(role, file_fd, "after")
            except BaseException as error:
                if self._failure_tracker is not None:
                    self._failure_tracker.descriptor_cleanup_failure(
                        role,
                        identity,
                        "close_barrier_after",
                        error,
                        current is not None,
                    )
                if current is None:
                    current = error
                else:
                    _append_secondary_failure(current, f"{role} after close", error)
        return current

    def close_all(self, primary: BaseException | None = None) -> None:
        current = primary
        for _, file_fd, _ in reversed(tuple(self._owned)):
            current = self.close(file_fd, current)
        if primary is None and current is not None:
            raise current

    @property
    def open_descriptors(self) -> tuple[_FileDescriptor, ...]:
        return tuple(file_fd for _, file_fd, _ in self._owned)

    def role_for(self, file_fd: _FileDescriptor) -> _DescriptorRole:
        matches = [entry for entry in self._owned if entry[1] == file_fd]
        if len(matches) != 1:
            raise ValueError("filesystem descriptor role is not owned exactly once")
        return matches[0][0]


class _RetainedPathChain:
    def __init__(self, root: Path, descriptor_role: _DescriptorRole) -> None:
        self.root = root
        self.descriptors = _DescriptorRegistry()
        self.descriptor_role = descriptor_role
        self.identities: list[tuple[NonblankText, _ScratchIdentity]] = []

    def open_existing_components(
        self,
        component_count: int,
        stage: _PathWalkStage,
    ) -> None:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        current_fd = self.descriptors.adopt(self.descriptor_role, os.open("/", directory_flags))
        self._record_component(stage, 0, "/", current_fd)
        for index, component in enumerate(self.root.parts[1:component_count], start=1):
            current_fd = self.descriptors.adopt(
                self.descriptor_role,
                os.open(component, directory_flags, dir_fd=current_fd),
            )
            self._record_component(stage, index, component, current_fd)

    def _record_component(
        self,
        stage: _PathWalkStage,
        component_index: G2ScratchComponentIndex,
        component: NonblankText,
        file_fd: _FileDescriptor,
    ) -> None:
        observed = os.fstat(file_fd)
        if not stat.S_ISDIR(observed.st_mode):
            raise NotADirectoryError(component)
        identity = (observed.st_dev, observed.st_ino)
        checked_identity = _scratch_component_barrier(stage, component_index, component, identity)
        self.identities.append((component, checked_identity))

    @property
    def leaf_fd(self) -> _FileDescriptor:
        descriptors = self.descriptors.open_descriptors
        if not descriptors:
            raise RuntimeError("retained pathname chain is not open")
        return descriptors[-1]

    def close(self, primary: BaseException | None = None) -> None:
        self.descriptors.close_all(primary)


def _require_platform_preflight() -> None:
    if sys.platform != "linux":
        raise OSError("Packet2C scratch boundary requires Linux")
    required_flags = (os.O_DIRECTORY, os.O_NOFOLLOW, os.O_CLOEXEC, os.O_EXCL)
    if any(type(flag) is not int or flag <= 0 for flag in required_flags):
        raise OSError("Packet2C required open flags are unavailable")
    required_parameters = (
        (signature(os.open).parameters, ("dir_fd",)),
        (signature(os.stat).parameters, ("dir_fd", "follow_symlinks")),
        (signature(os.mkdir).parameters, ("dir_fd",)),
        (signature(os.unlink).parameters, ("dir_fd",)),
        (signature(os.rmdir).parameters, ("dir_fd",)),
        (signature(os.replace).parameters, ("src_dir_fd", "dst_dir_fd")),
    )
    if any(name not in parameters for parameters, names in required_parameters for name in names):
        raise OSError("Packet2C required directory-relative signature is unavailable")
    if not callable(os.scandir) or not callable(os.readv) or not callable(os.fsync):
        raise OSError("Packet2C required descriptor operation is unavailable")


class _ScratchAdapter:
    def __init__(self, root: G2OptimizerScratchDirectory) -> None:
        self.root = Path(root)
        self._chain = _RetainedPathChain(self.root, "ancestor")
        self._child_fds: dict[ArtifactPath, _FileDescriptor] = {}
        self._root_fd: _FileDescriptor | None = None
        self._temporary_counter = 0
        self._pathname_revalidation_count = 0
        self._last_stage: NonblankText = "preflight_not_started"
        self._qualified = False
        self._failure_tracker: _FailurePointTracker | None = None
        self._active_writer_coordinates: G2FailureCoordinates | None = None
        self._last_writer_replaced = False
        self._last_writer_parent_fsync = False
        self._last_writer_primary_substage: _WriterSubstage | None = None
        self._last_writer_primary_position: G2FailurePosition | None = None
        self._writer_barrier_failed = False
        self._writer_primary_frozen = False
        self._lifecycle_barrier_failed = False

    def __enter__(self) -> _ScratchAdapter:
        try:
            _require_platform_preflight()
            self._last_stage = "platform_signature_preflight"
            self._chain.open_existing_components(len(self.root.parts) - 1, "initial_parent")
            parent_fd = self._chain.leaf_fd
            self._require_proc_descriptor_gate()
            self._last_stage = "requested_parent_fsync_before"
            _scratch_fault_barrier("requested_parent_fsync", "before")
            os.fsync(parent_fd)
            self._last_stage = "requested_parent_fsync_after"
            _scratch_fault_barrier("requested_parent_fsync", "after")
            leaf = self.root.parts[-1]
            try:
                os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise FileExistsError("optimizer scratch directory must not already exist")
            self._last_stage = "requested_root_mkdir_before"
            _scratch_fault_barrier("requested_root_mkdir", "before")
            os.mkdir(leaf, mode=0o700, dir_fd=parent_fd)
            self._last_stage = "requested_root_mkdir_after"
            _scratch_fault_barrier("requested_root_mkdir", "after")
            self._last_stage = "requested_root_parent_fsync_before"
            _scratch_fault_barrier("requested_root_parent_fsync", "before")
            os.fsync(parent_fd)
            self._last_stage = "requested_root_parent_fsync_after"
            _scratch_fault_barrier("requested_root_parent_fsync", "after")
            directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
            self._last_stage = "requested_root_open_before"
            _scratch_fault_barrier("requested_root_open", "before")
            root_fd = os.open(leaf, directory_flags, dir_fd=parent_fd)
            self._root_fd = self._chain.descriptors.adopt("scratch_root", root_fd)
            self._last_stage = "requested_root_open_after"
            _scratch_fault_barrier("requested_root_open", "after")
            self._last_stage = "requested_root_identity_before"
            _scratch_fault_barrier("requested_root_identity", "before")
            self._chain._record_component(
                "initial_parent",
                len(self.root.parts) - 1,
                leaf,
                root_fd,
            )
            self._last_stage = "requested_root_identity_after"
            _scratch_fault_barrier("requested_root_identity", "after")
            self._qualify_live_mutation()
            if self.inventory() != ():
                raise OSError("scratch mutation qualification left probe debris")
            self._qualified = True
            self._last_stage = "mutation_qualification_complete"
            return self
        except BaseException as error:
            self.close(error)
            raise

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, traceback
        self.close(exc)

    @property
    def root_fd(self) -> _FileDescriptor:
        if self._root_fd is None:
            raise RuntimeError("scratch adapter is not open")
        return self._root_fd

    @property
    def qualified(self) -> GatePassedFlag:
        return self._qualified

    @property
    def last_stage(self) -> NonblankText:
        return self._last_stage

    @property
    def pathname_revalidation_count(self) -> G2CheckpointOrdinal:
        return self._pathname_revalidation_count

    @property
    def retained_identities(self) -> tuple[tuple[NonblankText, _ScratchIdentity], ...]:
        return tuple(self._chain.identities)

    @property
    def last_writer_replaced(self) -> GatePassedFlag:
        return self._last_writer_replaced

    @property
    def last_writer_parent_fsync(self) -> GatePassedFlag:
        return self._last_writer_parent_fsync

    @property
    def last_writer_primary_substage(self) -> _WriterSubstage | None:
        return self._last_writer_primary_substage

    @property
    def last_writer_primary_position(self) -> G2FailurePosition | None:
        return self._last_writer_primary_position

    def failure_forensics(
        self,
        tracker: _FailurePointTracker,
    ) -> G2FailureForensics:
        inventory = tuple(path for path in self.inventory() if path != "adjoint-failure.json")
        artifacts: list[G2ForensicDirectoryArtifact | G2ForensicFileArtifact] = []
        file_digests: dict[ArtifactPath, tuple[G2DiskByteCount, Sha256Digest]] = {}
        for relative in inventory:
            parent_fd, leaf = self._open_parent(relative)
            file_fd: _FileDescriptor | None = None
            primary: BaseException | None = None
            try:
                observed = os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
                if stat.S_ISDIR(observed.st_mode):
                    artifacts.append(
                        G2ForensicDirectoryArtifact(
                            artifact_kind="directory",
                            path=relative,
                            device=observed.st_dev,
                            inode=observed.st_ino,
                        )
                    )
                    continue
                if not stat.S_ISREG(observed.st_mode):
                    raise ValueError("failure forensics found a nonregular artifact")
                file_fd = self._chain.descriptors.adopt(
                    "payload_file",
                    os.open(
                        leaf,
                        os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                        dir_fd=parent_fd,
                    ),
                )
                digest = sha256()
                remaining = observed.st_size
                while remaining:
                    chunk = os.read(file_fd, min(remaining, 65_536))
                    if not chunk:
                        raise ValueError("failure forensic file is truncated")
                    digest.update(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise ValueError("failure forensic file changed while reading")
                content_kind: Literal[
                    "raw_checkpoint",
                    "checkpoint_manifest",
                    "precleanup_record",
                    "accepted_record",
                ]
                if relative.startswith("segment-checkpoints/state-"):
                    content_kind = "raw_checkpoint"
                elif relative == "segment-checkpoints/checkpoint-manifest.json":
                    content_kind = "checkpoint_manifest"
                elif relative == "adjoint-precleanup.json":
                    content_kind = "precleanup_record"
                elif relative == "adjoint-result.json":
                    content_kind = "accepted_record"
                else:
                    raise ValueError("failure forensics found an unknown artifact")
                file_digest = digest.hexdigest()
                file_digests[relative] = (observed.st_size, file_digest)
                artifacts.append(
                    G2ForensicFileArtifact(
                        artifact_kind="file",
                        path=relative,
                        content_kind=content_kind,
                        device=observed.st_dev,
                        inode=observed.st_ino,
                        byte_length=observed.st_size,
                        sha256=file_digest,
                    )
                )
            except BaseException as error:
                primary = error
            finally:
                if file_fd is not None:
                    primary = self._chain.descriptors.close(file_fd, primary)
                primary = self._chain.descriptors.close(parent_fd, primary)
            if primary is not None:
                raise primary
        actual_raw_paths = {
            path for path in inventory if path.startswith("segment-checkpoints/state-")
        }
        raw_metadata = tuple(
            item.model_copy(
                update={
                    "byte_length": file_digests[item.path][0],
                    "sha256": file_digests[item.path][1],
                }
            )
            for item in tracker.raw_metadata
            if item.path in actual_raw_paths
        )
        manifest_path: ArtifactPath = "segment-checkpoints/checkpoint-manifest.json"
        manifest = tracker.manifest if manifest_path in inventory else None
        manifest_digest = file_digests[manifest_path][1] if manifest is not None else None
        lifecycle_state = _failure_lifecycle_state(
            inventory,
            tracker.schedule,
            raw_metadata,
            manifest is not None,
        )
        return G2FailureForensics(
            root=self.root,
            schedule=tracker.schedule,
            lifecycle_state=lifecycle_state,
            raw_metadata=raw_metadata,
            manifest=manifest,
            manifest_file_sha256=manifest_digest,
            artifacts=tuple(sorted(artifacts, key=lambda artifact: artifact.path)),
            artifact_count=len(artifacts),
        )

    def note_stage(self, stage: NonblankText) -> None:
        self._last_stage = stage

    def bind_failure_tracker(self, tracker: _FailurePointTracker) -> None:
        if self._failure_tracker is not None:
            raise RuntimeError("scratch failure tracker is already bound")
        self._failure_tracker = tracker
        self._chain.descriptors.bind_failure_tracker(tracker)

    def note_lifecycle(
        self,
        instance: G2RecordLifecycleInstance,
        position: _FaultPosition,
        coordinates: G2FailureCoordinates,
    ) -> None:
        self._last_stage = f"{instance}_{position}"
        if self._failure_tracker is not None:
            self._failure_tracker.lifecycle_point(instance, position, coordinates)

    def begin_lifecycle_body(self) -> None:
        if self._failure_tracker is not None:
            self._failure_tracker.mark_lifecycle_body_started()

    def close(self, primary: BaseException | None = None) -> None:
        current = primary
        descriptors = tuple(reversed(self._chain.descriptors.open_descriptors))
        self._child_fds.clear()
        self._root_fd = None
        for index, file_fd in enumerate(descriptors):
            position = (
                "first" if index == 0 else "last" if index == len(descriptors) - 1 else "middle"
            )
            stage = f"adapter_exit_{position}"
            try:
                _scratch_fault_barrier(stage, "before")
            except BaseException as error:
                if current is None:
                    current = error
                else:
                    _append_secondary_failure(current, f"{stage} before", error)
            current = self._chain.descriptors.close(file_fd, current)
            try:
                _scratch_fault_barrier(stage, "after")
            except BaseException as error:
                if current is None:
                    current = error
                else:
                    _append_secondary_failure(current, f"{stage} after", error)
        if primary is None and current is not None:
            raise current

    def mkdir(self, relative: ArtifactPath) -> None:
        self._create_durable_child(relative, "segment_directory")

    def write_atomic(
        self,
        relative: ArtifactPath,
        content: BinaryContent,
    ) -> None:
        if type(content) is not bytes:
            raise ValueError("raw atomic writer accepts only immutable bounded content")
        if len(content) > 4_194_304:
            raise ValueError("scratch JSON record exceeds its bounded size")
        role = self._writer_role(relative)
        if role == "raw":
            raise ValueError("raw checkpoint publication requires live registry authority")
        if role == "manifest":
            record: BaseModel = G2CheckpointManifest.model_validate_json(content, strict=True)
        elif role == "precleanup":
            record = G2PrecleanupAdjointRecord.model_validate_json(content, strict=True)
        elif role == "accepted":
            record = G2AcceptedAdjointEnvelope.model_validate_json(content, strict=True)
        else:
            record = _G2_ADJOINT_FAILURE_ADAPTER.validate_json(content, strict=True)
        if record.model_dump_json().encode("utf-8") != content:
            raise ValueError("scratch JSON record is not the exact canonical role encoding")
        self._write_atomic_view(relative, memoryview(content).cast("B"), role)

    def write_registered_checkpoint(
        self,
        relative: ArtifactPath,
        field: FourierVelocityField,
        authority: _CheckpointWriteAuthority,
    ) -> None:
        with authority.open_alias(relative, field) as full:
            self._write_atomic_view(relative, full.view, "raw", full)

    def read_registered_checkpoint(
        self,
        relative: ArtifactPath,
        target: FourierVelocityField,
        authority: _CheckpointReadAuthority,
    ) -> Sha256Digest:
        parent_fd, leaf = self._open_parent(relative)
        file_fd: int | None = None
        primary: BaseException | None = None
        digest: Sha256Digest | None = None
        try:
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    leaf,
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=parent_fd,
                ),
            )
            self._require_regular_length(file_fd, target.nbytes)
            with authority.open_alias(relative, target) as full:
                offset = 0
                while offset < len(full.view):
                    with full.slice(
                        "checkpoint_read_slice",
                        offset,
                        len(full.view) - offset,
                    ) as current:
                        _registered_alias_pair_observer(full, current)
                        count = os.readv(file_fd, [current.view])
                    if count <= 0:
                        raise ValueError("raw checkpoint is truncated")
                    offset += count
                if os.read(file_fd, 1):
                    raise ValueError("raw checkpoint has appended bytes")
                _registered_full_alias_observer(full)
                digest = sha256(full.view).hexdigest()
        except BaseException as error:
            primary = error
        primary = self._close_operation_descriptors(file_fd, parent_fd, primary)
        if primary is not None:
            raise primary
        if digest is None:
            raise RuntimeError("checkpoint reader completed without a digest")
        return digest

    def read_small(self, relative: ArtifactPath) -> BinaryContent:
        parent_fd, leaf = self._open_parent(relative)
        file_fd: int | None = None
        primary: BaseException | None = None
        content: BinaryContent | None = None
        try:
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    leaf,
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=parent_fd,
                ),
            )
            file_stat = os.fstat(file_fd)
            if not stat.S_ISREG(file_stat.st_mode) or file_stat.st_size > 4_194_304:
                raise ValueError("scratch JSON record is not a bounded regular file")
            chunks: list[bytes] = []
            remaining = file_stat.st_size
            while remaining:
                chunk = os.read(file_fd, min(remaining, 65_536))
                if not chunk:
                    raise ValueError("scratch JSON record is truncated")
                chunks.append(chunk)
                remaining -= len(chunk)
            if os.read(file_fd, 1):
                raise ValueError("scratch JSON record changed while reading")
            content = b"".join(chunks)
        except BaseException as error:
            primary = error
        primary = self._close_operation_descriptors(file_fd, parent_fd, primary)
        if primary is not None:
            raise primary
        if content is None:
            raise RuntimeError("small scratch reader completed without content")
        return content

    def compare_registered_checkpoint(
        self,
        relative: ArtifactPath,
        authority: _CheckpointCompareAuthority,
    ) -> Sha256Digest:
        parent_fd, leaf = self._open_parent(relative)
        file_fd: int | None = None
        primary: BaseException | None = None
        observed_digest: Sha256Digest | None = None
        try:
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    leaf,
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=parent_fd,
                ),
            )
            with authority.open_aliases(relative) as aliases:
                expected = aliases.expected
                comparison = aliases.comparison
                self._require_regular_length(file_fd, len(expected.view))
                digest = sha256()
                offset = 0
                while offset < len(expected.view):
                    requested = min(len(comparison.view), len(expected.view) - offset)
                    with comparison.slice(
                        "checkpoint_compare_buffer_slice",
                        0,
                        requested,
                    ) as read_slice:
                        _registered_alias_pair_observer(comparison, read_slice)
                        count = os.readv(file_fd, [read_slice.view])
                    if count <= 0:
                        raise ValueError("raw checkpoint is truncated")
                    with comparison.slice(
                        "checkpoint_compare_buffer_slice",
                        0,
                        count,
                    ) as observed_slice:
                        with expected.slice(
                            "checkpoint_compare_expected_slice",
                            offset,
                            count,
                        ) as expected_slice:
                            _registered_alias_pair_observer(comparison, observed_slice)
                            _registered_alias_pair_observer(expected, expected_slice)
                            digest.update(observed_slice.view)
                            if observed_slice.view != expected_slice.view:
                                raise ValueError(
                                    "regenerated checkpoint endpoint changed raw bytes"
                                )
                    offset += count
                if os.read(file_fd, 1):
                    raise ValueError("raw checkpoint has appended bytes")
                observed_digest = digest.hexdigest()
        except BaseException as error:
            primary = error
        primary = self._close_operation_descriptors(file_fd, parent_fd, primary)
        if primary is not None:
            raise primary
        if observed_digest is None:
            raise RuntimeError("checkpoint comparator completed without a digest")
        return observed_digest

    def unlink(self, relative: ArtifactPath) -> None:
        parent_fd, leaf = self._open_parent(relative)
        primary: BaseException | None = None
        try:
            os.unlink(leaf, dir_fd=parent_fd)
        except BaseException as error:
            primary = error
        primary = self._chain.descriptors.close(parent_fd, primary)
        if primary is not None:
            raise primary

    def sync_directory(self, relative: ArtifactPath) -> None:
        directory_fd = self._child_fds.get(relative)
        if directory_fd is None:
            raise RuntimeError("scratch child directory is not retained")
        os.fsync(directory_fd)

    def sync_root(self) -> None:
        os.fsync(self.root_fd)

    def remove_empty_directory(self, relative: ArtifactPath) -> None:
        child_fd = self._child_fds.pop(relative, None)
        if child_fd is None:
            raise RuntimeError("scratch child directory is not retained")
        close_error = self._chain.descriptors.close(child_fd)
        if close_error is not None:
            raise close_error
        os.rmdir(str(relative), dir_fd=self.root_fd)

    def inventory(self) -> tuple[ArtifactPath, ...]:
        paths: list[ArtifactPath] = []
        self._inventory_directory(self.root_fd, PurePosixPath(), paths)
        return tuple(sorted(paths))

    def revalidate_pathname(self) -> None:
        self._pathname_revalidation_count += 1
        stage: _PathWalkStage = (
            "first_revalidation"
            if self._pathname_revalidation_count == 1
            else "second_revalidation"
        )
        observed = _RetainedPathChain(self.root, "ancestor")
        primary: BaseException | None = None
        try:
            observed.open_existing_components(len(self.root.parts), stage)
            if observed.identities != self._chain.identities:
                raise OSError("optimizer scratch pathname identity changed")
        except BaseException as error:
            primary = error
        observed.close(primary)
        if primary is not None:
            raise primary

    def _open_parent(self, relative: ArtifactPath) -> tuple[_FileDescriptor, NonblankText]:
        path = PurePosixPath(relative)
        if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
            raise ValueError("scratch path must be normalized and relative")
        parent_parts = path.parts[:-1]
        if not parent_parts:
            source_fd = self.root_fd
        elif len(parent_parts) == 1 and parent_parts[0] in self._child_fds:
            source_fd = self._child_fds[parent_parts[0]]
        else:
            raise ValueError("scratch path parent is not a retained child directory")
        return self._chain.descriptors.duplicate_owned(source_fd), path.parts[-1]

    @staticmethod
    def _require_regular_length(
        file_fd: _FileDescriptor,
        expected_length: FourierFieldByteLength,
    ) -> None:
        file_stat = os.fstat(file_fd)
        if not stat.S_ISREG(file_stat.st_mode):
            raise ValueError("raw checkpoint must be a regular file")
        if file_stat.st_size != expected_length:
            raise ValueError("raw checkpoint byte length changed")

    def _inventory_directory(
        self,
        directory_fd: _FileDescriptor,
        prefix: PurePosixPath,
        paths: list[ArtifactPath],
    ) -> None:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        with os.scandir(directory_fd) as entries:
            for entry in entries:
                relative = prefix / entry.name
                rendered = str(relative)
                entry_stat = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(entry_stat.st_mode):
                    raise ValueError("scratch inventory contains a symlink")
                paths.append(rendered)
                if stat.S_ISDIR(entry_stat.st_mode):
                    child_fd = self._chain.descriptors.adopt(
                        "operation_parent",
                        os.open(entry.name, directory_flags, dir_fd=directory_fd),
                    )
                    primary: BaseException | None = None
                    try:
                        self._inventory_directory(child_fd, relative, paths)
                    except BaseException as error:
                        primary = error
                    primary = self._chain.descriptors.close(child_fd, primary)
                    if primary is not None:
                        raise primary
                elif not stat.S_ISREG(entry_stat.st_mode):
                    raise ValueError("scratch inventory contains a nonregular path")

    def _require_proc_descriptor_gate(self) -> None:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        current_fd = self._chain.descriptors.open_descriptors[0]
        opened: list[_FileDescriptor] = []
        primary: BaseException | None = None
        try:
            for component in ("proc", str(os.getpid()), "fd"):
                current_fd = self._chain.descriptors.adopt(
                    "ancestor",
                    os.open(component, directory_flags, dir_fd=current_fd),
                )
                opened.append(current_fd)
            with os.scandir(current_fd):
                pass
        except BaseException as error:
            primary = error
        for file_fd in reversed(opened):
            primary = self._chain.descriptors.close(file_fd, primary)
        if primary is not None:
            raise primary

    def _create_durable_child(
        self,
        relative: ArtifactPath,
        role: Literal["qualification_directory", "segment_directory"],
    ) -> _FileDescriptor:
        path = PurePosixPath(relative)
        if path.is_absolute() or len(path.parts) != 1 or path.parts[0] in {"", ".", ".."}:
            raise ValueError("scratch child directory must be one normalized component")
        stage_prefix = "qualification" if role == "qualification_directory" else "segment"
        tracker = self._failure_tracker
        singleton = tracker.singleton() if tracker is not None else None
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_mkdir", "before", singleton)
        self._last_stage = f"{stage_prefix}_mkdir_before"
        self.lifecycle_barrier(f"{stage_prefix}_mkdir", "before")
        if role == "segment_directory" and singleton is not None:
            self.begin_lifecycle_body()
        os.mkdir(path.parts[0], mode=0o700, dir_fd=self.root_fd)
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_mkdir", "after", singleton)
        self._last_stage = f"{stage_prefix}_mkdir_after"
        self.lifecycle_barrier(f"{stage_prefix}_mkdir", "after")
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_root_fsync", "before", singleton)
        self._last_stage = f"{stage_prefix}_root_fsync_before"
        self.lifecycle_barrier(f"{stage_prefix}_root_fsync", "before")
        if role == "segment_directory" and singleton is not None:
            self.begin_lifecycle_body()
        os.fsync(self.root_fd)
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_root_fsync", "after", singleton)
        self._last_stage = f"{stage_prefix}_root_fsync_after"
        self.lifecycle_barrier(f"{stage_prefix}_root_fsync", "after")
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_open_identity", "before", singleton)
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        self._last_stage = f"{stage_prefix}_open_before"
        self.lifecycle_barrier(f"{stage_prefix}_open", "before")
        if role == "segment_directory" and singleton is not None:
            self.begin_lifecycle_body()
        child_fd = self._chain.descriptors.adopt(
            role,
            os.open(path.parts[0], directory_flags, dir_fd=self.root_fd),
        )
        self._last_stage = f"{stage_prefix}_open_after"
        self.lifecycle_barrier(f"{stage_prefix}_open", "after")
        self._last_stage = f"{stage_prefix}_identity_before"
        self.lifecycle_barrier(f"{stage_prefix}_identity", "before")
        child_stat = os.fstat(child_fd)
        if not stat.S_ISDIR(child_stat.st_mode):
            raise NotADirectoryError(path.parts[0])
        if role == "segment_directory" and singleton is not None:
            self.note_lifecycle("segment_open_identity", "after", singleton)
        self._last_stage = f"{stage_prefix}_identity_after"
        self.lifecycle_barrier(f"{stage_prefix}_identity", "after")
        self._child_fds[str(relative)] = child_fd
        return child_fd

    def _qualify_live_mutation(self) -> None:
        qualification_path: ArtifactPath = ".packet2c-qualification"
        child_fd = self._create_durable_child(qualification_path, "qualification_directory")
        temporary = ".probe.tmp"
        destination = "probe.bin"
        file_fd: _FileDescriptor | None = None
        read_fd: _FileDescriptor | None = None
        primary: BaseException | None = None
        try:
            self._last_stage = "qualification_temporary_open_before"
            _scratch_fault_barrier("qualification_temporary_open", "before")
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    temporary,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                    0o600,
                    dir_fd=child_fd,
                ),
            )
            self._last_stage = "qualification_temporary_open_after"
            _scratch_fault_barrier("qualification_temporary_open", "after")
            probe = memoryview(b"packet2c")
            self._last_stage = "qualification_write_before"
            _scratch_fault_barrier("qualification_write", "before")
            offset = 0
            while offset < len(probe):
                written = os.write(file_fd, probe[offset:])
                if written <= 0:
                    raise OSError("qualification writer made no progress")
                offset += written
            self._last_stage = "qualification_write_after"
            _scratch_fault_barrier("qualification_write", "after")
            self._last_stage = "qualification_flush_before"
            _scratch_fault_barrier("qualification_flush", "before")
            with os.fdopen(file_fd, "wb", closefd=False) as stream:
                stream.flush()
            self._last_stage = "qualification_flush_after"
            _scratch_fault_barrier("qualification_flush", "after")
            self._last_stage = "qualification_file_fsync_before"
            _scratch_fault_barrier("qualification_file_fsync", "before")
            os.fsync(file_fd)
            self._last_stage = "qualification_file_fsync_after"
            _scratch_fault_barrier("qualification_file_fsync", "after")
            self._last_stage = "qualification_replace_before"
            _scratch_fault_barrier("qualification_replace", "before")
            os.replace(temporary, destination, src_dir_fd=child_fd, dst_dir_fd=child_fd)
            self._last_stage = "qualification_replace_after"
            _scratch_fault_barrier("qualification_replace", "after")
            self._last_stage = "qualification_directory_fsync_before"
            _scratch_fault_barrier("qualification_directory_fsync", "before")
            os.fsync(child_fd)
            self._last_stage = "qualification_directory_fsync_after"
            _scratch_fault_barrier("qualification_directory_fsync", "after")
            destination_stat = os.stat(destination, dir_fd=child_fd, follow_symlinks=False)
            if not stat.S_ISREG(destination_stat.st_mode):
                raise OSError("qualification destination is not regular")
            with os.scandir(child_fd) as entries:
                if tuple(sorted(entry.name for entry in entries)) != (destination,):
                    raise OSError("qualification directory scan changed")
            read_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(destination, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=child_fd),
            )
            if not stat.S_ISREG(os.fstat(read_fd).st_mode):
                raise OSError("qualification reader did not open a regular file")
            destination_bytes = bytearray(len(probe))
            if os.readv(read_fd, [memoryview(destination_bytes)]) <= 0:
                raise OSError("qualification readv made no progress")
            if bytes(destination_bytes) != bytes(probe):
                raise OSError("qualification readv changed bytes")
            self._last_stage = "qualification_unlink_before"
            _scratch_fault_barrier("qualification_unlink", "before")
            os.unlink(destination, dir_fd=child_fd)
            self._last_stage = "qualification_unlink_after"
            _scratch_fault_barrier("qualification_unlink", "after")
            close_error = self._chain.descriptors.close(read_fd)
            read_fd = None
            if close_error is not None:
                raise close_error
            close_error = self._chain.descriptors.close(file_fd)
            file_fd = None
            if close_error is not None:
                raise close_error
            close_error = self._chain.descriptors.close(child_fd)
            if close_error is not None:
                raise close_error
            self._child_fds.pop(qualification_path)
            self._last_stage = "qualification_rmdir_before"
            _scratch_fault_barrier("qualification_rmdir", "before")
            os.rmdir(qualification_path, dir_fd=self.root_fd)
            self._last_stage = "qualification_rmdir_after"
            _scratch_fault_barrier("qualification_rmdir", "after")
            self._last_stage = "qualification_final_root_fsync_before"
            _scratch_fault_barrier("qualification_final_root_fsync", "before")
            os.fsync(self.root_fd)
            self._last_stage = "qualification_final_root_fsync_after"
            _scratch_fault_barrier("qualification_final_root_fsync", "after")
        except BaseException as error:
            primary = error
        if read_fd is not None:
            primary = self._chain.descriptors.close(read_fd, primary)
        if file_fd is not None:
            primary = self._chain.descriptors.close(file_fd, primary)
        if primary is not None:
            raise primary

    @staticmethod
    def _writer_role(relative: ArtifactPath) -> _WriterRole:
        if relative == "segment-checkpoints/checkpoint-manifest.json":
            return "manifest"
        if relative == "adjoint-precleanup.json":
            return "precleanup"
        if relative == "adjoint-result.json":
            return "accepted"
        if relative == "adjoint-failure.json":
            return "failure_record"
        path = PurePosixPath(relative)
        if (
            len(path.parts) == 2
            and path.parts[0] == "segment-checkpoints"
            and path.parts[1].startswith("state-")
            and path.parts[1].endswith(".c16")
            and len(path.parts[1]) == len("state-00000000.c16")
            and path.parts[1][len("state-") : -len(".c16")].isdigit()
        ):
            return "raw"
        raise ValueError("scratch JSON writer path has no registered role")

    def _write_atomic_view(
        self,
        relative: ArtifactPath,
        view: memoryview,
        role: _WriterRole,
        full_alias: _AliasLease | None = None,
    ) -> None:
        if role == "raw":
            if full_alias is None:
                raise ValueError("raw writer requires a live full-span registry alias")
            alias_record = full_alias._registry._alias_record(full_alias.token)
            full_alias.require_exact("checkpoint_write_full", view)
            if (
                alias_record.role != "checkpoint_write_full"
                or alias_record.view is not view
                or alias_record.byte_length != view.nbytes
                or view.nbytes != full_alias._registry.configuration.field_bytes
            ):
                raise ValueError("raw writer alias does not cover the exact registered field")
        elif full_alias is not None:
            raise ValueError("small-record writer cannot accept a raw registry alias")
        tracker = self._failure_tracker
        if tracker is not None:
            self._active_writer_coordinates = (
                tracker.checkpoint(int(PurePosixPath(relative).stem.removeprefix("state-")))
                if role == "raw"
                else tracker.singleton()
            )
        parent_fd: _FileDescriptor | None = None
        file_fd: _FileDescriptor | None = None
        temporary: NonblankText | None = None
        replaced = False
        self._last_writer_replaced = False
        self._last_writer_parent_fsync = False
        self._last_writer_primary_substage = None
        self._last_writer_primary_position = None
        self._writer_barrier_failed = False
        self._writer_primary_frozen = False
        primary: BaseException | None = None
        try:
            self._atomic_stage(role, "parent_open", "before", None)
            parent_fd, leaf = self._open_parent(relative)
            self._atomic_stage(role, "parent_open", "after", None)
            self._temporary_counter += 1
            temporary = f".{leaf}.tmp-{self._temporary_counter:08d}"
            self._atomic_stage(role, "temporary_open", "before", None)
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    temporary,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                    0o600,
                    dir_fd=parent_fd,
                ),
            )
            self._atomic_stage(role, "temporary_open", "after", file_fd)
            bounds = (0, len(view) // 3, (2 * len(view)) // 3, len(view))
            substages: tuple[_WriterSubstage, ...] = (
                "write_first",
                "write_middle",
                "write_final",
            )
            for substage, start, end in zip(substages, bounds[:-1], bounds[1:], strict=True):
                self._atomic_stage(role, substage, "before", file_fd)
                offset = start
                while offset < end:
                    if full_alias is None:
                        written = os.write(file_fd, view[offset:end])
                    else:
                        with full_alias.slice(
                            "checkpoint_write_slice",
                            offset,
                            end - offset,
                        ) as current:
                            _registered_alias_pair_observer(full_alias, current)
                            written = os.write(file_fd, current.view)
                    if written <= 0:
                        raise OSError("scratch writer made no progress")
                    offset += written
                self._atomic_stage(role, substage, "after", file_fd)
            self._atomic_stage(role, "stream_flush", "before", file_fd)
            with os.fdopen(file_fd, "wb", closefd=False) as stream:
                stream.flush()
            self._atomic_stage(role, "stream_flush", "after", file_fd)
            self._atomic_stage(role, "file_fsync", "before", file_fd)
            os.fsync(file_fd)
            self._atomic_stage(role, "file_fsync", "after", file_fd)
            self._atomic_stage(role, "replace", "before", file_fd)
            os.replace(temporary, leaf, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            replaced = True
            self._last_writer_replaced = True
            self._atomic_stage(role, "replace", "after", file_fd)
            self._atomic_stage(role, "parent_fsync", "before", file_fd)
            os.fsync(parent_fd)
            self._last_writer_parent_fsync = True
            self._atomic_stage(role, "parent_fsync", "after", file_fd)
        except BaseException as error:
            if tracker is not None and not self._writer_barrier_failed:
                tracker.mark_current_during()
            self._writer_primary_frozen = True
            stage_prefix = f"writer_{role}_"
            if self._last_stage.startswith(stage_prefix):
                stage_parts = self._last_stage.removeprefix(stage_prefix).split("_")
                primary_substage = "_".join(stage_parts[:-1])
                primary_position = stage_parts[-1]
                if primary_substage in (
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
                ):
                    self._last_writer_primary_substage = cast(
                        _WriterSubstage,
                        primary_substage,
                    )
                if primary_position in ("before", "during", "after"):
                    self._last_writer_primary_position = cast(
                        G2FailurePosition,
                        primary_position,
                    )
            primary = error
        if primary is not None and temporary is not None and parent_fd is not None and not replaced:
            cleanup_position: G2FailurePosition = "before"
            try:
                self._atomic_stage(role, "cleanup_unlink", "before", file_fd)
                cleanup_position = "during"
                try:
                    os.unlink(temporary, dir_fd=parent_fd)
                except FileNotFoundError:
                    pass
                cleanup_position = "after"
                self._atomic_stage(role, "cleanup_unlink", "after", file_fd)
            except BaseException as error:
                if tracker is not None:
                    tracker.atomic_cleanup_failure(
                        role,
                        "cleanup_unlink",
                        cleanup_position,
                        error,
                    )
                _append_secondary_failure(primary, "atomic temporary unlink", error)
            cleanup_position = "before"
            try:
                self._atomic_stage(role, "cleanup_fsync", "before", file_fd)
                cleanup_position = "during"
                os.fsync(parent_fd)
                cleanup_position = "after"
                self._atomic_stage(role, "cleanup_fsync", "after", file_fd)
            except BaseException as error:
                if tracker is not None:
                    tracker.atomic_cleanup_failure(
                        role,
                        "cleanup_fsync",
                        cleanup_position,
                        error,
                    )
                _append_secondary_failure(primary, "atomic cleanup directory fsync", error)
        if file_fd is not None:
            try:
                self._atomic_stage(role, "file_close", "before", file_fd)
            except BaseException as error:
                if primary is None:
                    primary = error
                    self._writer_primary_frozen = True
                else:
                    _append_secondary_failure(primary, "atomic file pre-close", error)
            primary = self._chain.descriptors.close(file_fd, primary)
            try:
                self._atomic_stage(role, "file_close", "after", file_fd)
            except BaseException as error:
                if primary is None:
                    primary = error
                else:
                    _append_secondary_failure(primary, "atomic file post-close", error)
        if parent_fd is not None:
            primary = self._chain.descriptors.close(parent_fd, primary)
        if primary is not None:
            self._active_writer_coordinates = None
            self._writer_primary_frozen = False
            raise primary
        self._active_writer_coordinates = None
        self._writer_primary_frozen = False

    def _atomic_stage(
        self,
        role: _WriterRole,
        substage: _WriterSubstage,
        position: _FaultPosition,
        file_fd: _FileDescriptor | None,
    ) -> None:
        self._last_stage = f"writer_{role}_{substage}_{position}"
        if self._failure_tracker is not None and not self._writer_primary_frozen:
            coordinates = self._active_writer_coordinates
            if coordinates is None:
                raise RuntimeError("atomic writer has no bound failure coordinates")
            self._failure_tracker.writer_point(role, substage, position, coordinates)
        self._writer_barrier_failed = False
        try:
            _atomic_writer_barrier(role, substage, position, file_fd)
        except BaseException:
            self._writer_barrier_failed = True
            raise

    def lifecycle_barrier(self, stage: NonblankText, position: _FaultPosition) -> None:
        self._lifecycle_barrier_failed = False
        try:
            _scratch_fault_barrier(stage, position)
        except BaseException:
            self._lifecycle_barrier_failed = True
            raise

    def _close_operation_descriptors(
        self,
        file_fd: _FileDescriptor | None,
        parent_fd: _FileDescriptor,
        primary: BaseException | None,
    ) -> BaseException | None:
        current = primary
        if file_fd is not None:
            current = self._chain.descriptors.close(file_fd, current)
        return self._chain.descriptors.close(parent_fd, current)


class _ScratchAuditReader:
    def __init__(self, root: G2OptimizerScratchDirectory) -> None:
        self.root = Path(root)
        self._chain = _RetainedPathChain(self.root, "audit_ancestor")

    def __enter__(self) -> _ScratchAuditReader:
        _require_platform_preflight()
        try:
            self._chain.open_existing_components(len(self.root.parts), "audit")
            return self
        except BaseException as error:
            self._chain.close(error)
            raise

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, traceback
        self._chain.close(exc)

    @property
    def root_fd(self) -> _FileDescriptor:
        return self._chain.leaf_fd

    def read_small(self, relative: ArtifactPath) -> BinaryContent:
        path = PurePosixPath(relative)
        if (
            path.is_absolute()
            or len(path.parts) not in (1, 2)
            or any(part in {"", ".", ".."} for part in path.parts)
            or (len(path.parts) == 2 and path.parts[0] != "segment-checkpoints")
        ):
            raise ValueError("audit record path must use the normalized retained shape")
        parent_fd = self.root_fd
        child_fd: _FileDescriptor | None = None
        primary: BaseException | None = None
        file_fd: _FileDescriptor | None = None
        content: BinaryContent = b""
        try:
            if len(path.parts) == 2:
                child_fd = self._chain.descriptors.adopt(
                    "audit_child",
                    os.open(
                        path.parts[0],
                        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                        dir_fd=self.root_fd,
                    ),
                )
                parent_fd = child_fd
            file_fd = self._chain.descriptors.adopt(
                "payload_file",
                os.open(
                    path.parts[-1],
                    os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                    dir_fd=parent_fd,
                ),
            )
            file_stat = os.fstat(file_fd)
            if not stat.S_ISREG(file_stat.st_mode) or file_stat.st_size > 4_194_304:
                raise ValueError("audit record is not a bounded regular file")
            chunks: list[bytes] = []
            remaining = file_stat.st_size
            while remaining:
                chunk = os.read(file_fd, min(remaining, 65_536))
                if not chunk:
                    raise ValueError("audit record is truncated")
                chunks.append(chunk)
                remaining -= len(chunk)
            if os.read(file_fd, 1):
                raise ValueError("audit record changed while reading")
            content = b"".join(chunks)
        except BaseException as error:
            primary = error
        if file_fd is not None:
            primary = self._chain.descriptors.close(file_fd, primary)
        if child_fd is not None:
            primary = self._chain.descriptors.close(child_fd, primary)
        if primary is not None:
            raise primary
        return content

    def forensic_artifacts(
        self,
        inventory: tuple[ArtifactPath, ...],
    ) -> tuple[G2ForensicDirectoryArtifact | G2ForensicFileArtifact, ...]:
        artifacts: list[G2ForensicDirectoryArtifact | G2ForensicFileArtifact] = []
        for relative in inventory:
            if relative == "adjoint-failure.json":
                continue
            path = PurePosixPath(relative)
            parent_fd = self.root_fd
            child_fd: _FileDescriptor | None = None
            file_fd: _FileDescriptor | None = None
            primary: BaseException | None = None
            try:
                if len(path.parts) == 2:
                    child_fd = self._chain.descriptors.adopt(
                        "audit_child",
                        os.open(
                            path.parts[0],
                            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                            dir_fd=self.root_fd,
                        ),
                    )
                    parent_fd = child_fd
                observed = os.stat(path.parts[-1], dir_fd=parent_fd, follow_symlinks=False)
                if stat.S_ISDIR(observed.st_mode):
                    artifacts.append(
                        G2ForensicDirectoryArtifact(
                            artifact_kind="directory",
                            path=relative,
                            device=observed.st_dev,
                            inode=observed.st_ino,
                        )
                    )
                    continue
                if not stat.S_ISREG(observed.st_mode):
                    raise ValueError("audit forensics found a nonregular artifact")
                file_fd = self._chain.descriptors.adopt(
                    "payload_file",
                    os.open(
                        path.parts[-1],
                        os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                        dir_fd=parent_fd,
                    ),
                )
                digest = sha256()
                remaining = observed.st_size
                while remaining:
                    chunk = os.read(file_fd, min(remaining, 65_536))
                    if not chunk:
                        raise ValueError("audit forensic file is truncated")
                    digest.update(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise ValueError("audit forensic file changed while reading")
                artifacts.append(
                    G2ForensicFileArtifact(
                        artifact_kind="file",
                        path=relative,
                        content_kind=_forensic_content_kind(relative),
                        device=observed.st_dev,
                        inode=observed.st_ino,
                        byte_length=observed.st_size,
                        sha256=digest.hexdigest(),
                    )
                )
            except BaseException as error:
                primary = error
            finally:
                if file_fd is not None:
                    primary = self._chain.descriptors.close(file_fd, primary)
                if child_fd is not None:
                    primary = self._chain.descriptors.close(child_fd, primary)
            if primary is not None:
                raise primary
        return tuple(sorted(artifacts, key=lambda artifact: artifact.path))

    def inventory(self) -> tuple[ArtifactPath, ...]:
        paths: list[ArtifactPath] = []
        self._inventory_directory(self.root_fd, PurePosixPath(), paths)
        return tuple(sorted(paths))

    def revalidate_pathname(self) -> None:
        observed = _RetainedPathChain(self.root, "audit_ancestor")
        primary: BaseException | None = None
        try:
            observed.open_existing_components(len(self.root.parts), "audit")
            if observed.identities != self._chain.identities:
                raise OSError("audit scratch pathname identity changed")
        except BaseException as error:
            primary = error
        observed.close(primary)
        if primary is not None:
            raise primary

    def _inventory_directory(
        self,
        directory_fd: _FileDescriptor,
        prefix: PurePosixPath,
        paths: list[ArtifactPath],
    ) -> None:
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        with os.scandir(directory_fd) as entries:
            for entry in entries:
                relative = prefix / entry.name
                rendered = str(relative)
                entry_stat = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(entry_stat.st_mode):
                    raise ValueError("audit inventory contains a symlink")
                paths.append(rendered)
                if stat.S_ISDIR(entry_stat.st_mode):
                    child_fd = self._chain.descriptors.adopt(
                        "audit_child",
                        os.open(entry.name, directory_flags, dir_fd=directory_fd),
                    )
                    primary: BaseException | None = None
                    try:
                        self._inventory_directory(child_fd, relative, paths)
                    except BaseException as error:
                        primary = error
                    primary = self._chain.descriptors.close(child_fd, primary)
                    if primary is not None:
                        raise primary
                elif not stat.S_ISREG(entry_stat.st_mode):
                    raise ValueError("audit inventory contains a nonregular path")


_G2_ADJOINT_FAILURE_ADAPTER: TypeAdapter[G2AdjointFailure] = TypeAdapter(G2AdjointFailure)


def _forensic_content_kind(
    relative: ArtifactPath,
) -> Literal[
    "raw_checkpoint",
    "checkpoint_manifest",
    "precleanup_record",
    "accepted_record",
]:
    if relative.startswith("segment-checkpoints/state-"):
        return "raw_checkpoint"
    if relative == "segment-checkpoints/checkpoint-manifest.json":
        return "checkpoint_manifest"
    if relative == "adjoint-precleanup.json":
        return "precleanup_record"
    if relative == "adjoint-result.json":
        return "accepted_record"
    raise ValueError("forensic artifact has no registered content role")


def _require_known_audit_inventory(inventory: tuple[ArtifactPath, ...]) -> None:
    top_level = {
        "adjoint-result.json",
        "adjoint-precleanup.json",
        "adjoint-failure.json",
        "segment-checkpoints",
    }
    for relative in inventory:
        if ".tmp-" in relative or relative.startswith(".packet2c-qualification"):
            raise ValueError("scratch audit inventory contains an interrupted temporary")
        path = PurePosixPath(relative)
        if len(path.parts) == 1:
            if relative not in top_level:
                raise ValueError("scratch audit inventory contains an unknown top-level path")
            continue
        if len(path.parts) != 2 or path.parts[0] != "segment-checkpoints":
            raise ValueError("scratch audit inventory escapes the known segment shape")
        leaf = path.parts[1]
        if leaf == "checkpoint-manifest.json":
            continue
        if not (
            leaf.startswith("state-")
            and leaf.endswith(".c16")
            and len(leaf) == len("state-00000000.c16")
            and leaf[len("state-") : -len(".c16")].isdigit()
        ):
            raise ValueError("scratch audit inventory contains an unknown segment artifact")


def _require_canonical_audit_record(record: BaseModel, raw: BinaryContent) -> None:
    if record.model_dump_json().encode("utf-8") != raw:
        raise ValueError("scratch audit record is not canonical JSON")


def _require_precleanup_audit_grammar(
    precleanup: G2PrecleanupAdjointRecord,
    manifest_raw: BinaryContent | None,
    inventory: tuple[ArtifactPath, ...],
    forensic_artifacts: tuple[
        G2ForensicDirectoryArtifact | G2ForensicFileArtifact,
        ...,
    ],
) -> None:
    precleanup_path: ArtifactPath = "adjoint-precleanup.json"
    directory: ArtifactPath = "segment-checkpoints"
    manifest_path: ArtifactPath = "segment-checkpoints/checkpoint-manifest.json"
    if directory not in inventory:
        if inventory != (precleanup_path,):
            raise ValueError("precleanup-only audit inventory is not exact")
        return
    if manifest_raw is None:
        if inventory != (precleanup_path, directory):
            raise ValueError("precleanup empty-segment audit inventory is not exact")
        return
    manifest = G2CheckpointManifest.model_validate_json(manifest_raw, strict=True)
    _require_canonical_audit_record(manifest, manifest_raw)
    payload = precleanup.payload
    if (
        manifest.trajectory_context_sha256 != payload.trajectory_context.digest
        or manifest.schedule != payload.checkpoint_schedule
        or manifest.digest != payload.retained_manifest_sha256
    ):
        raise ValueError("precleanup manifest differs from its trajectory authority")
    expected_raw_paths = tuple(item.path for item in manifest.checkpoints)
    observed_raw_paths = tuple(
        relative for relative in inventory if relative.startswith("segment-checkpoints/state-")
    )
    if not any(
        observed_raw_paths == expected_raw_paths[suffix_start:]
        for suffix_start in range(len(expected_raw_paths) + 1)
    ):
        raise ValueError("precleanup raw inventory is not an exact cleanup suffix")
    expected_inventory = tuple(
        sorted((precleanup_path, directory, manifest_path, *observed_raw_paths))
    )
    if inventory != expected_inventory:
        raise ValueError("precleanup manifest audit inventory is not exact")
    file_artifacts = {
        artifact.path: artifact
        for artifact in forensic_artifacts
        if isinstance(artifact, G2ForensicFileArtifact)
    }
    metadata_by_path = {item.path: item for item in manifest.checkpoints}
    for raw_path in observed_raw_paths:
        metadata = metadata_by_path[raw_path]
        artifact = file_artifacts.get(raw_path)
        if (
            artifact is None
            or artifact.content_kind != "raw_checkpoint"
            or artifact.byte_length != metadata.byte_length
            or artifact.sha256 != metadata.sha256
        ):
            raise ValueError("precleanup raw artifact differs from manifest metadata")


def audit_g2_scratch(request: G2ScratchAuditRequest) -> G2ScratchAuditResult:
    request = G2ScratchAuditRequest.model_validate(request.model_dump(), strict=True)
    empty_inventory: tuple[ArtifactPath, ...] = ()
    try:
        with _ScratchAuditReader(request.root) as reader:
            inventory = reader.inventory()
            _require_known_audit_inventory(inventory)
            forensic_artifacts = reader.forensic_artifacts(inventory)
            accepted_raw = (
                reader.read_small("adjoint-result.json")
                if "adjoint-result.json" in inventory
                else None
            )
            precleanup_raw = (
                reader.read_small("adjoint-precleanup.json")
                if "adjoint-precleanup.json" in inventory
                else None
            )
            failure_raw = (
                reader.read_small("adjoint-failure.json")
                if "adjoint-failure.json" in inventory
                else None
            )
            manifest_raw = (
                reader.read_small("segment-checkpoints/checkpoint-manifest.json")
                if "segment-checkpoints/checkpoint-manifest.json" in inventory
                else None
            )
            if reader.inventory() != inventory:
                raise ValueError("scratch audit inventory changed while reading")
            if reader.forensic_artifacts(inventory) != forensic_artifacts:
                raise ValueError("scratch audit artifacts changed while reading")
            reader.revalidate_pathname()
    except (OSError, ValueError, ValidationError) as error:
        return G2ScratchAuditInvalid(
            state_kind="invalid_or_incomplete",
            lifecycle="invalid",
            authority="audit_only",
            root=request.root,
            inventory=empty_inventory,
            inventory_count=0,
            durability_proven_after_process_loss=False,
            reason=_failure_message(error),
        )
    try:
        if failure_raw is not None:
            failure = _G2_ADJOINT_FAILURE_ADAPTER.validate_json(failure_raw, strict=True)
            _require_canonical_audit_record(failure, failure_raw)
            if (
                failure.failure_forensics.root != request.root
                or failure.failure_forensics.artifacts != forensic_artifacts
                or failure.failure_forensics.artifact_count != len(forensic_artifacts)
            ):
                raise ValueError("failure record differs from retained forensic artifacts")
            for raw_item in failure.failure_forensics.raw_metadata:
                matching = tuple(
                    artifact
                    for artifact in forensic_artifacts
                    if isinstance(artifact, G2ForensicFileArtifact)
                    and artifact.path == raw_item.path
                )
                if len(matching) != 1 or matching[0].sha256 != raw_item.sha256:
                    raise ValueError("failure raw metadata differs from retained bytes")
            return G2ScratchAuditFailure(
                state_kind="typed_failure",
                lifecycle="failed",
                authority="audit_only",
                root=request.root,
                inventory=inventory,
                inventory_count=len(inventory),
                durability_proven_after_process_loss=False,
                failure_file_sha256=sha256(failure_raw).hexdigest(),
                failure_kind=failure.failure_kind,
                phase=failure.phase,
                failure_point=failure.failure_point,
                failure_forensics=failure.failure_forensics,
                secondary_failures=failure.secondary_failures,
            )
        accepted = (
            G2AcceptedAdjointEnvelope.model_validate_json(accepted_raw, strict=True)
            if accepted_raw is not None
            else None
        )
        precleanup = (
            G2PrecleanupAdjointRecord.model_validate_json(precleanup_raw, strict=True)
            if precleanup_raw is not None
            else None
        )
        if accepted is not None and accepted_raw is not None:
            _require_canonical_audit_record(accepted, accepted_raw)
        if precleanup is not None and precleanup_raw is not None:
            _require_canonical_audit_record(precleanup, precleanup_raw)
        if accepted is not None and accepted.payload.scratch.root != request.root:
            raise ValueError("accepted record scratch identity differs from inspected root")
        if precleanup is not None and precleanup.payload.scratch.root != request.root:
            raise ValueError("precleanup record scratch identity differs from inspected root")
        if accepted is not None and precleanup is not None:
            if accepted_raw is None or precleanup_raw is None:
                raise RuntimeError("parsed scratch records lost their source bytes")
            if accepted.payload != precleanup.payload:
                raise ValueError("accepted and precleanup payloads differ")
            if inventory != ("adjoint-precleanup.json", "adjoint-result.json"):
                raise ValueError("accepted-plus-precleanup audit inventory is not exact")
            return G2ScratchAuditAcceptedAndPrecleanup(
                state_kind="accepted_and_precleanup",
                lifecycle="accepted_with_precleanup",
                authority="audit_only",
                root=request.root,
                inventory=inventory,
                inventory_count=len(inventory),
                durability_proven_after_process_loss=False,
                accepted_file_sha256=sha256(accepted_raw).hexdigest(),
                precleanup_file_sha256=sha256(precleanup_raw).hexdigest(),
                payload_sha256=accepted.payload_sha256,
                covector_kind=accepted.payload.covector_kind,
                terminal_enstrophy=accepted.payload.objective.terminal_enstrophy,
            )
        if accepted is not None and inventory == ("adjoint-result.json",):
            if accepted_raw is None:
                raise RuntimeError("parsed accepted record lost its source bytes")
            return G2ScratchAuditAccepted(
                state_kind="accepted_record",
                lifecycle="accepted",
                authority="audit_only",
                root=request.root,
                inventory=inventory,
                inventory_count=len(inventory),
                durability_proven_after_process_loss=False,
                accepted_file_sha256=sha256(accepted_raw).hexdigest(),
                payload_sha256=accepted.payload_sha256,
                covector_kind=accepted.payload.covector_kind,
                terminal_enstrophy=accepted.payload.objective.terminal_enstrophy,
            )
        if precleanup is not None:
            if precleanup_raw is None:
                raise RuntimeError("parsed precleanup record lost its source bytes")
            _require_precleanup_audit_grammar(
                precleanup,
                manifest_raw,
                inventory,
                forensic_artifacts,
            )
            return G2ScratchAuditPrecleanup(
                state_kind="precleanup_or_partial_cleanup",
                lifecycle="precleanup",
                authority="audit_only",
                root=request.root,
                inventory=inventory,
                inventory_count=len(inventory),
                durability_proven_after_process_loss=False,
                precleanup_file_sha256=sha256(precleanup_raw).hexdigest(),
                payload_sha256=precleanup.payload_sha256,
                covector_kind=precleanup.payload.covector_kind,
                terminal_enstrophy=precleanup.payload.objective.terminal_enstrophy,
            )
        raise ValueError("scratch inventory contains no recognized authoritative record shape")
    except (ValueError, ValidationError) as error:
        return G2ScratchAuditInvalid(
            state_kind="invalid_or_incomplete",
            lifecycle="invalid",
            authority="audit_only",
            root=request.root,
            inventory=inventory,
            inventory_count=len(inventory),
            durability_proven_after_process_loss=False,
            reason=_failure_message(error),
        )


class G2OptimizerEvaluatorContext:
    def __init__(self) -> None:
        self._active = False
        self._context_generation: _ContextGeneration | None = None
        self._current_call: _CallBinding | None = None
        self._pending_receipt: _ReceiptBinding | None = None
        self._pending_capability: _PendingCapabilityBinding | None = None
        self._state_only_calls = 0
        self._state_tangent_calls = 0
        self._checkpointed_adjoint_calls = 0
        self._diagnostic_calls = 0
        self._capabilities: dict[G2AdjointCapability, _CapabilityBinding] = {}
        self._observed_arrays: list[weakref.ReferenceType[FourierVelocityField]] = []
        self._observed_io_objects: list[weakref.ReferenceType[object]] = []

    def __enter__(self) -> G2OptimizerEvaluatorContext:
        if self._active:
            raise RuntimeError("optimizer evaluator context is already active")
        self._context_generation = _ContextGeneration()
        self._current_call = None
        self._pending_receipt = None
        self._pending_capability = None
        self._active = True
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, exc, traceback
        self._capabilities.clear()
        self._pending_capability = None
        self._pending_receipt = None
        self._current_call = None
        self._context_generation = None
        self._active = False

    def consume(self, call_kind: _CallKind) -> _MutableOperationTrace:
        if not self._active:
            raise RuntimeError("optimizer evaluator context is not active")
        generation = self._context_generation
        if generation is None:
            raise RuntimeError("optimizer evaluator context generation is absent")
        self._invalidate_current_authority()
        if call_kind == "state_only":
            self._state_only_calls += 1
        elif call_kind == "state_tangent":
            self._state_tangent_calls += 1
        elif call_kind == "checkpointed_adjoint":
            self._checkpointed_adjoint_calls += 1
        else:
            raise ValueError("optimizer evaluator call kind is not registered")
        self._current_call = _CallBinding(
            context_generation=generation,
            call_identity=_CallIdentity(),
            call_kind=call_kind,
        )
        return _MutableOperationTrace(call_kind)

    @property
    def observed_array_references(
        self,
    ) -> tuple[weakref.ReferenceType[FourierVelocityField], ...]:
        return tuple(self._observed_arrays)

    @property
    def _observed_io_references(self) -> tuple[weakref.ReferenceType[object], ...]:
        return tuple(self._observed_io_objects)

    def backing_registry(
        self,
        configuration: _RegistryConfiguration,
    ) -> _LiveBackingRegistry:
        if not self._active:
            raise RuntimeError("optimizer evaluator context is not active")
        call = self._current_call
        if call is None or configuration.call_kind != call.call_kind:
            raise RuntimeError("backing registry is not bound to the current evaluator call")
        return _LiveBackingRegistry(configuration, self, call)

    def ledger(self) -> G2JobCallLedger:
        return G2JobCallLedger(
            state_only_call=self._state_only_calls,
            state_tangent_call=self._state_tangent_calls,
            checkpointed_adjoint_call=self._checkpointed_adjoint_calls,
            diagnostic_call=self._diagnostic_calls,
        )

    def require_capability(
        self,
        capability: G2AdjointCapability,
        payload_sha256: Sha256Digest,
        file_sha256: Sha256Digest,
    ) -> None:
        if not self._active:
            raise RuntimeError("optimizer evaluator context is not active")
        current = self._current_call
        generation = self._context_generation
        registered = next(
            (binding for token, binding in self._capabilities.items() if token is capability),
            None,
        )
        if (
            registered is None
            or current is None
            or generation is None
            or registered.call.context_generation is not generation
            or registered.call.call_identity is not current.call_identity
            or registered.call.call_kind != "checkpointed_adjoint"
            or registered.payload_sha256 != payload_sha256
            or registered.file_sha256 != file_sha256
        ):
            raise ValueError("optimizer adjoint capability is not registered for this exact result")

    def _observe_array(
        self,
        reference: weakref.ReferenceType[FourierVelocityField],
    ) -> None:
        self._observed_arrays.append(reference)

    def _observe_io_object(self, reference: weakref.ReferenceType[object]) -> None:
        self._observed_io_objects.append(reference)

    def _accept_clean_registry_exit(self, call: _CallBinding) -> None:
        current = self._current_call
        if (
            not self._active
            or current is None
            or current.context_generation is not call.context_generation
            or current.call_identity is not call.call_identity
            or current.call_kind != call.call_kind
            or self._pending_receipt is not None
            or self._pending_capability is not None
        ):
            raise RuntimeError("clean registry exit is stale, foreign, or duplicated")
        self._pending_receipt = _ReceiptBinding(
            receipt=_CleanRegistryReceipt(),
            call=current,
        )

    def _reserve_adjoint_capability(self) -> G2AdjointCapability:
        current = self._current_call
        receipt = self._pending_receipt
        if (
            not self._active
            or current is None
            or current.call_kind != "checkpointed_adjoint"
            or receipt is None
            or receipt.call.context_generation is not current.context_generation
            or receipt.call.call_identity is not current.call_identity
            or self._pending_capability is not None
        ):
            raise RuntimeError("adjoint capability reservation lacks an exact clean receipt")
        capability = G2AdjointCapability()
        self._pending_capability = _PendingCapabilityBinding(
            receipt=receipt,
            capability=capability,
        )
        return capability

    def _commit_adjoint_result(
        self,
        result: G2ObjectiveAdjointResult | G2CalibrationAdjointResult,
    ) -> None:
        current = self._current_call
        pending = self._pending_capability
        self._pending_capability = None
        self._pending_receipt = None
        if (
            not self._active
            or current is None
            or current.call_kind != "checkpointed_adjoint"
            or pending is None
            or pending.receipt.call.context_generation is not current.context_generation
            or pending.receipt.call.call_identity is not current.call_identity
            or pending.capability is not result.capability
            or self._capabilities
        ):
            raise RuntimeError("adjoint capability commit is stale, foreign, or duplicated")
        payload_sha = sha256(
            result.accepted_envelope.payload.model_dump_json().encode("utf-8")
        ).hexdigest()
        file_sha = sha256(result.accepted_envelope.model_dump_json().encode("utf-8")).hexdigest()
        if (
            payload_sha != result.accepted_envelope.payload_sha256
            or file_sha != result.accepted_file_sha256
        ):
            raise ValueError("adjoint capability commit content changed")
        _adjoint_finalization_barrier("digest_construction")
        self._capabilities[result.capability] = _CapabilityBinding(
            call=current,
            payload_sha256=payload_sha,
            file_sha256=file_sha,
        )
        _adjoint_finalization_barrier("capability_commit")

    def _invalidate_current_authority(self) -> None:
        self._capabilities.clear()
        self._pending_capability = None
        self._pending_receipt = None
        self._current_call = None


class _AuthorityRollback:
    __slots__ = ("_context",)

    def __init__(self, context: G2OptimizerEvaluatorContext) -> None:
        self._context = context

    def __enter__(self) -> _AuthorityRollback:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc, traceback
        if exc_type is not None:
            self._context._invalidate_current_authority()


def build_checkpoint_schedule(
    grid_size: GridSize,
    step_count: IntegrationStepCount,
    policy: G2CheckpointPolicy,
) -> G2CheckpointSchedule:
    stride: G2CheckpointStride = (
        ceil(sqrt(step_count))
        if isinstance(policy, G2ProductionCheckpointPolicy)
        else policy.checkpoint_stride
    )
    indices = tuple(sorted({0, *range(stride, step_count + 1, stride), step_count}))
    field_bytes = 3 * grid_size**3 * 16
    comparison_chunk_bytes = min(field_bytes // 2, 1_048_576)
    checkpoint_count = ceil(step_count / stride) + 1
    return G2CheckpointSchedule(
        policy=policy,
        grid_size=grid_size,
        step_count=step_count,
        checkpoint_stride=stride,
        indices=indices,
        checkpoint_count=checkpoint_count,
        field_bytes=field_bytes,
        comparison_chunk_bytes=comparison_chunk_bytes,
        checkpoint_disk_bytes=checkpoint_count * field_bytes,
        historical_ceiling_bytes=(stride + 1) * field_bytes + comparison_chunk_bytes,
    )


def _registry_configuration(
    request: G2StateOnlyRequest
    | G2StateTangentRequest
    | G2ObjectiveAdjointRequest
    | G2CalibrationAdjointRequest,
    call_kind: _CallKind,
) -> _RegistryConfiguration:
    grid_size = request.trajectory_context.grid_size
    field_bytes = 3 * grid_size**3 * COMPLEX_DTYPE.itemsize
    return _RegistryConfiguration(
        call_kind=call_kind,
        field_shape=(3, grid_size, grid_size, grid_size),
        field_bytes=field_bytes,
        comparison_chunk_bytes=min(field_bytes // 2, 1_048_576),
    )


def evaluate_state_only(
    context: G2OptimizerEvaluatorContext,
    request: G2StateOnlyRequest,
) -> G2StateOnlyResult:
    trace = context.consume("state_only")
    request = G2StateOnlyRequest.model_validate(request.model_dump(), strict=True)
    trace.event("lazy_integrator_construct")
    integrator = _CountingIntegrator(request, trace)
    operators = integrator.operators
    with context.backing_registry(_registry_configuration(request, "state_only")) as registry:
        state = _canonical_field(operators.project(request.optimized_initial_field.as_array()))
        trace.allocate("accepted_state")
        state_token = registry.register_array("accepted_state", state)
        _require_structure(operators, state, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        accepted_initial = freeze_optimizer_fourier_field(state)
        accepted_initial_token = registry.register_output(
            "accepted_initial_state_output",
            accepted_initial,
        )
        for _step in range(request.trajectory_context.step_count):
            next_state = _canonical_field(integrator.step(state))
            trace.forward_steps += 1
            trace.allocate("accepted_state")
            registry.replace_array(state_token, next_state)
            state = next_state
            del next_state
        _require_structure(operators, state, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        terminal = freeze_optimizer_fourier_field(state)
        trace.allocate("terminal_state_snapshot")
        terminal_token = registry.register_output("terminal_state_output", terminal)
        operation_trace = trace.result(
            4 * request.trajectory_context.step_count,
            8 * request.trajectory_context.step_count + 2,
        )
        objective = G2ObjectiveEvaluationRecord(
            record_kind="terminal_enstrophy_objective",
            optimized_initial_sha256=sha256(request.optimized_initial_field.to_bytes()).hexdigest(),
            trajectory_context_sha256=request.trajectory_context.digest,
            terminal_state_sha256=_field_digest(state),
            terminal_step=request.trajectory_context.step_count,
            terminal_time=(
                request.trajectory_context.step_count * request.trajectory_context.time_step
            ),
            terminal_enstrophy=_direct_enstrophy(operators, state),
        )
        pending = _PendingStateOutputs(
            accepted_initial=accepted_initial,
            accepted_initial_token=accepted_initial_token,
            terminal=terminal,
            terminal_token=terminal_token,
        )
        registry.release(state_token)
        del state
        registry.prepare_output_transfers(
            ("accepted_initial_state_output", "terminal_state_output")
        )
        registry.transfer_output(
            pending.accepted_initial_token,
            "accepted_initial_state_output",
            pending.accepted_initial,
        )
        registry.transfer_output(
            pending.terminal_token,
            "terminal_state_output",
            pending.terminal,
        )
        registry.require_transfers_complete_and_empty()
    result = G2StateOnlyResult(
        result_kind="state_only",
        request=request,
        accepted_initial_state=pending.accepted_initial,
        terminal_state=pending.terminal,
        objective=objective,
        operation_trace=operation_trace,
        job_ledger=context.ledger(),
    )
    if (
        result.accepted_initial_state.to_bytes() is not pending.accepted_initial.to_bytes()
        or result.terminal_state.to_bytes() is not pending.terminal.to_bytes()
    ):
        raise ValueError("state-only result did not bind its transferred output backing")
    return result


def evaluate_state_tangent(
    context: G2OptimizerEvaluatorContext,
    request: G2StateTangentRequest,
) -> G2StateTangentResult:
    trace = context.consume("state_tangent")
    request = G2StateTangentRequest.model_validate(request.model_dump(), strict=True)
    trace.event("lazy_integrator_construct")
    integrator = _CountingIntegrator(request, trace)
    operators = integrator.operators
    with context.backing_registry(_registry_configuration(request, "state_tangent")) as registry:
        state = _canonical_field(operators.project(request.optimized_initial_field.as_array()))
        tangent = _canonical_field(operators.project(request.initial_tangent.as_array()))
        trace.allocate("accepted_state")
        state_token = registry.register_array("accepted_state", state)
        tangent_token = registry.register_array("current_tangent", tangent)
        _require_structure(operators, state, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        _require_structure(operators, tangent, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        accepted_state = freeze_optimizer_fourier_field(state)
        accepted_state_token = registry.register_output(
            "accepted_initial_state_output",
            accepted_state,
        )
        accepted_tangent = freeze_optimizer_fourier_field(tangent)
        accepted_tangent_token = registry.register_output(
            "accepted_initial_tangent_output",
            accepted_tangent,
        )
        for _step in range(request.trajectory_context.step_count):
            next_fields, diagnostics = integrator.step_with_tangent(state, tangent)
            next_state, next_tangent = next_fields
            del next_fields, diagnostics
            next_state = _canonical_field(next_state)
            next_tangent = _canonical_field(next_tangent)
            trace.forward_steps += 1
            trace.allocate("accepted_state")
            registry.replace_array(state_token, next_state)
            registry.replace_array(tangent_token, next_tangent)
            state = next_state
            tangent = next_tangent
            del next_state, next_tangent
        _require_structure(operators, state, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        _require_structure(operators, tangent, G2_EVALUATOR_STRUCTURE_TOLERANCE)
        terminal_state = freeze_optimizer_fourier_field(state)
        trace.allocate("terminal_state_snapshot")
        terminal_state_token = registry.register_output(
            "terminal_state_output",
            terminal_state,
        )
        terminal_tangent = freeze_optimizer_fourier_field(tangent)
        trace.allocate("terminal_tangent_snapshot")
        terminal_tangent_token = registry.register_output(
            "terminal_tangent_output",
            terminal_tangent,
        )
        operation_trace = trace.result(
            8 * request.trajectory_context.step_count,
            24 * request.trajectory_context.step_count + 4,
        )
        pending = _PendingTangentOutputs(
            accepted_initial_state=accepted_state,
            accepted_initial_state_token=accepted_state_token,
            accepted_initial_tangent=accepted_tangent,
            accepted_initial_tangent_token=accepted_tangent_token,
            terminal_state=terminal_state,
            terminal_state_token=terminal_state_token,
            terminal_tangent=terminal_tangent,
            terminal_tangent_token=terminal_tangent_token,
        )
        registry.release(state_token)
        registry.release(tangent_token)
        del state, tangent
        transfer_roles: tuple[_OutputRole, ...] = (
            "accepted_initial_state_output",
            "accepted_initial_tangent_output",
            "terminal_state_output",
            "terminal_tangent_output",
        )
        registry.prepare_output_transfers(transfer_roles)
        registry.transfer_output(
            pending.accepted_initial_state_token,
            "accepted_initial_state_output",
            pending.accepted_initial_state,
        )
        registry.transfer_output(
            pending.accepted_initial_tangent_token,
            "accepted_initial_tangent_output",
            pending.accepted_initial_tangent,
        )
        registry.transfer_output(
            pending.terminal_state_token,
            "terminal_state_output",
            pending.terminal_state,
        )
        registry.transfer_output(
            pending.terminal_tangent_token,
            "terminal_tangent_output",
            pending.terminal_tangent,
        )
        registry.require_transfers_complete_and_empty()
    result = G2StateTangentResult(
        result_kind="state_tangent",
        request=request,
        accepted_initial_state=pending.accepted_initial_state,
        accepted_initial_tangent=pending.accepted_initial_tangent,
        terminal_state=pending.terminal_state,
        terminal_tangent=pending.terminal_tangent,
        operation_trace=operation_trace,
        job_ledger=context.ledger(),
    )
    observed_output_backings = (
        result.accepted_initial_state.to_bytes(),
        result.accepted_initial_tangent.to_bytes(),
        result.terminal_state.to_bytes(),
        result.terminal_tangent.to_bytes(),
    )
    expected_output_backings = (
        pending.accepted_initial_state.to_bytes(),
        pending.accepted_initial_tangent.to_bytes(),
        pending.terminal_state.to_bytes(),
        pending.terminal_tangent.to_bytes(),
    )
    if any(
        observed is not expected
        for observed, expected in zip(
            observed_output_backings,
            expected_output_backings,
            strict=True,
        )
    ):
        raise ValueError("state-tangent result did not bind its transferred output backing")
    return result


def _checkpoint_path(step_index: StepIndex) -> ArtifactPath:
    return f"segment-checkpoints/state-{step_index:08d}.c16"


def _checkpoint_metadata(
    schedule: G2CheckpointSchedule,
    step_index: StepIndex,
    field: FourierVelocityField,
) -> G2RawCheckpointMetadata:
    return G2RawCheckpointMetadata(
        path=_checkpoint_path(step_index),
        role="accepted_state_checkpoint",
        step_index=step_index,
        shape=(3, schedule.grid_size, schedule.grid_size, schedule.grid_size),
        dtype="<c16",
        layout="C",
        storage_format="raw-no-header",
        byte_length=schedule.field_bytes,
        sha256=_field_digest(field),
    )


def _require_manifest_file(
    adapter: _ScratchAdapter,
    retained: G2CheckpointManifest,
) -> None:
    raw = adapter.read_small("segment-checkpoints/checkpoint-manifest.json")
    observed = G2CheckpointManifest.model_validate_json(raw, strict=True)
    if observed != retained or sha256(raw).hexdigest() != retained.digest:
        raise ValueError("disk checkpoint manifest differs from retained authority")


def _require_checkpoint_inventory(
    adapter: _ScratchAdapter,
    schedule: G2CheckpointSchedule,
) -> None:
    expected = tuple(
        sorted(
            (
                "segment-checkpoints",
                "segment-checkpoints/checkpoint-manifest.json",
                *(_checkpoint_path(index) for index in schedule.indices),
            )
        )
    )
    if adapter.inventory() != expected:
        raise ValueError("scratch checkpoint inventory differs from its schedule")


def _checkpoint_registry_barrier(
    adapter: _ScratchAdapter,
    schedule: G2CheckpointSchedule,
    registry: _LiveBackingRegistry,
) -> None:
    tracker = adapter._failure_tracker
    if tracker is None or tracker.manifest is None:
        raise RuntimeError("checkpoint registry validation lacks retained authority")
    retained = tracker.manifest
    expected_paths = tuple(checkpoint.path for checkpoint in retained.checkpoints)
    raw_entries = tuple(
        (token, record)
        for token, record in registry._records.items()
        if record.role == "raw_checkpoint_file"
    )
    registered_paths = tuple(record.raw_path for _, record in raw_entries)
    if (
        retained.schedule != schedule
        or len(raw_entries) != schedule.checkpoint_count
        or set(registered_paths) != set(expected_paths)
        or len({id(token) for token, _ in raw_entries}) != len(raw_entries)
        or any(registry.raw_path(token) != record.raw_path for token, record in raw_entries)
    ):
        raise ValueError("live raw checkpoint registry differs from retained authority")


def _failure_lifecycle_state(
    inventory: tuple[ArtifactPath, ...],
    schedule: G2CheckpointSchedule,
    raw_metadata: tuple[G2RawCheckpointMetadata, ...],
    manifest_present: GatePassedFlag,
) -> G2FailureLifecycleState:
    directory: ArtifactPath = "segment-checkpoints"
    manifest_path: ArtifactPath = "segment-checkpoints/checkpoint-manifest.json"
    precleanup: ArtifactPath = "adjoint-precleanup.json"
    accepted: ArtifactPath = "adjoint-result.json"
    raw_paths = tuple(_checkpoint_path(step) for step in schedule.indices)
    present_raw = tuple(item.path for item in raw_metadata)
    observed = set(inventory)
    if inventory == ():
        return "empty_root"
    if inventory == (directory,):
        return "empty_segment"
    if observed == {accepted}:
        return "accepted_only"
    if observed == {precleanup}:
        return "precleanup_only"
    if observed == {precleanup, accepted}:
        return "precleanup_and_accepted"
    if observed == {precleanup, directory}:
        return "precleanup_segment_empty"
    if observed == {precleanup, directory, manifest_path}:
        return "precleanup_manifest_empty"
    raw_set = set(present_raw)
    base = {directory, *raw_set}
    if observed == base and present_raw == raw_paths[: len(present_raw)]:
        return "complete_raw" if present_raw == raw_paths else "raw_prefix"
    if manifest_present and observed == base | {manifest_path} and present_raw == raw_paths:
        return "manifest_complete"
    if (
        manifest_present
        and observed == base | {manifest_path, precleanup}
        and present_raw == raw_paths
    ):
        return "precleanup_complete"
    if precleanup in observed and directory in observed:
        with_manifest = manifest_path in observed
        allowed = {precleanup, directory, *raw_set}
        if with_manifest:
            allowed.add(manifest_path)
        if observed == allowed:
            suffix = raw_paths[len(raw_paths) - len(present_raw) :]
            if present_raw == suffix:
                return "cleanup_suffix"
    raise ValueError("failure forensic inventory is not a phase-valid lifecycle state")


def _failure_message(error: BaseException) -> NonblankText:
    return str(error) or type(error).__name__


def _write_failure_record(
    adapter: _ScratchAdapter,
    tracker: _FailurePointTracker,
    error: BaseException,
) -> None:
    failure_point = tracker.current
    if failure_point is None:
        raise RuntimeError("adjoint failure has no exact failure point")
    secondary_start = len(tracker.secondary_failures)
    preparation_stage: Literal[
        "forensics_snapshot",
        "failure_model_construction",
        "canonical_serialization",
        "strict_writer_preflight",
    ] = "forensics_snapshot"
    preparation_position: G2FailurePosition = "before"
    try:
        _failure_record_preparation_barrier(preparation_stage, "before")
        preparation_position = "during"
        forensics = adapter.failure_forensics(tracker)
        preparation_position = "after"
        _failure_record_preparation_barrier(preparation_stage, "after")
        preparation_stage = "failure_model_construction"
        preparation_position = "before"
        _failure_record_preparation_barrier(preparation_stage, "before")
        preparation_position = "during"
        is_interruption = not isinstance(error, Exception)
        if isinstance(error, OSError) or is_interruption or tracker.phase == "cleanup":
            record: G2OperationalAdjointFailure | G2DeterministicAdjointFailure = (
                G2OperationalAdjointFailure(
                    lifecycle="failed",
                    failure_kind="operational",
                    phase=tracker.phase,
                    failure_point=failure_point,
                    failure_forensics=forensics,
                    message=_failure_message(error),
                    secondary_failures=tuple(tracker.secondary_failures),
                    operation_trace=tracker.trace.partial(),
                    progress=tracker.trace.failure_progress(),
                    job_ledger=tracker.context.ledger(),
                )
            )
        else:
            record = G2DeterministicAdjointFailure(
                lifecycle="failed",
                failure_kind="deterministic",
                phase=tracker.phase,
                failure_point=failure_point,
                failure_forensics=forensics,
                message=_failure_message(error),
                secondary_failures=tuple(tracker.secondary_failures),
                operation_trace=tracker.trace.partial(),
                progress=tracker.trace.failure_progress(),
                job_ledger=tracker.context.ledger(),
            )
        preparation_position = "after"
        _failure_record_preparation_barrier(preparation_stage, "after")
        preparation_stage = "canonical_serialization"
        preparation_position = "before"
        _failure_record_preparation_barrier(preparation_stage, "before")
        preparation_position = "during"
        record_bytes = record.model_dump_json().encode("utf-8")
        preparation_position = "after"
        _failure_record_preparation_barrier(preparation_stage, "after")
        preparation_stage = "strict_writer_preflight"
        preparation_position = "before"
        _failure_record_preparation_barrier(preparation_stage, "before")
        preparation_position = "during"
        checked = _G2_ADJOINT_FAILURE_ADAPTER.validate_json(record_bytes, strict=True)
        if checked.model_dump_json().encode("utf-8") != record_bytes:
            raise ValueError("failure record is not canonical before publication")
        preparation_position = "after"
        _failure_record_preparation_barrier(preparation_stage, "after")
    except BaseException as write_error:
        note = G2FailureRecordPreparationWriteFailure(
            write_failure_kind="preparation",
            substage=preparation_stage,
            position=preparation_position,
            exception_kind=type(write_error).__name__,
            message=_failure_message(write_error),
            primary_origin=(
                "resource_cleanup"
                if isinstance(tracker.current, G2ResourceCleanupFailurePoint)
                else "stage_operation"
            ),
            secondary_failures=tuple(tracker.secondary_failures[secondary_start:]),
        )
        error.add_note(f"failure_record_write_failure:{note.model_dump_json()}")
        raise
    try:
        adapter.write_atomic("adjoint-failure.json", record_bytes)
    except BaseException as write_error:
        substage = adapter.last_writer_primary_substage or "file_close"
        position = adapter.last_writer_primary_position or "during"
        atomic_note = G2FailureRecordAtomicWriteFailure(
            write_failure_kind="atomic",
            role="failure_record",
            primary_origin=(
                "resource_cleanup"
                if isinstance(tracker.current, G2ResourceCleanupFailurePoint)
                else "writer_stage"
            ),
            substage=substage,
            position=position,
            exception_kind=type(write_error).__name__,
            message=_failure_message(write_error),
            destination_replaced=adapter.last_writer_replaced,
            parent_fsync_completed=adapter.last_writer_parent_fsync,
            secondary_failures=tuple(tracker.secondary_failures[secondary_start:]),
        )
        error.add_note(f"failure_record_write_failure:{atomic_note.model_dump_json()}")
        raise


def _objective_record(
    request: G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest,
    terminal: FourierVelocityField,
    operators: SpectralOperators,
) -> G2ObjectiveEvaluationRecord:
    trajectory = request.trajectory_context
    return G2ObjectiveEvaluationRecord(
        record_kind="terminal_enstrophy_objective",
        optimized_initial_sha256=sha256(request.optimized_initial_field.to_bytes()).hexdigest(),
        trajectory_context_sha256=trajectory.digest,
        terminal_state_sha256=_field_digest(terminal),
        terminal_step=trajectory.step_count,
        terminal_time=trajectory.step_count * trajectory.time_step,
        terminal_enstrophy=_direct_enstrophy(operators, terminal),
    )


def _terminal_covector(
    request: G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest,
    terminal: FourierVelocityField,
    operators: _CountingSpectralOperators,
) -> FourierVelocityField:
    if isinstance(request, G2ObjectiveAdjointRequest):
        covector = _canonical_field(
            operators.project(operators.wave_number_squared * operators.project(terminal))
        )
    else:
        covector = np.array(
            request.terminal_probe.as_array(),
            dtype=COMPLEX_DTYPE,
            order="C",
            copy=True,
        )
    _require_structure(operators, covector, request.structure_tolerance)
    return covector


def _accepted_payload(
    request: G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest,
    retained: G2CheckpointManifest,
    evidence: tuple[
        G2ObjectiveEvaluationRecord,
        G2PerCallOperationTrace,
        G2JobCallLedger,
        G2StorageEvidence,
        tuple[G2ReverseStepDigest, ...],
    ],
    digests: tuple[Sha256Digest, Sha256Digest, Sha256Digest, Sha256Digest],
) -> G2AcceptedAdjointPayload:
    objective, operation_trace, job_ledger, storage, reverse_steps = evidence
    accepted_initial, terminal, terminal_covector, initial_covector = digests
    if isinstance(request, G2ObjectiveAdjointRequest):
        target_enstrophy = request.target_enstrophy
        initial_covector_role: Literal[
            "terminal_enstrophy_gradient", "calibration_initial_covector"
        ] = "terminal_enstrophy_gradient"
        objective_gradient = True
    else:
        target_enstrophy = None
        initial_covector_role = "calibration_initial_covector"
        objective_gradient = False
    return G2AcceptedAdjointPayload(
        covector_kind=request.covector_kind,
        trajectory_context=request.trajectory_context,
        target_enstrophy=target_enstrophy,
        optimized_initial_sha256=sha256(request.optimized_initial_field.to_bytes()).hexdigest(),
        accepted_initial_sha256=accepted_initial,
        terminal_state_sha256=terminal,
        objective=objective,
        terminal_covector_sha256=terminal_covector,
        initial_covector_sha256=initial_covector,
        initial_covector_role=initial_covector_role,
        objective_gradient=objective_gradient,
        retained_manifest_sha256=retained.digest,
        checkpoint_schedule=retained.schedule,
        operation_trace=operation_trace,
        job_ledger=job_ledger,
        storage=storage,
        reverse_steps=reverse_steps,
        scratch=G2ScratchEvidence(
            root=request.scratch_directory,
            inventory=("adjoint-result.json",),
            inventory_count=1,
        ),
    )


def _confirm_accepted_writer(adapter: _ScratchAdapter) -> None:
    if adapter.last_stage != "writer_accepted_file_close_after":
        raise RuntimeError("accepted writer did not complete its durability order")


def _confirm_precleanup_removed(adapter: _ScratchAdapter) -> None:
    if adapter.last_stage != "precleanup_unlink_after":
        raise RuntimeError("precleanup removal did not complete")


def _confirm_root_fsync(adapter: _ScratchAdapter) -> None:
    if adapter.last_stage != "final_root_fsync_after":
        raise RuntimeError("accepted root fsync did not complete")


def _confirm_final_inventory(inventory: tuple[ArtifactPath, ...]) -> None:
    if inventory != ("adjoint-result.json",):
        raise ValueError("accepted adjoint scratch inventory is not final")


def _confirm_accepted_reread(
    retained: G2AcceptedAdjointEnvelope,
    expected: G2AcceptedAdjointEnvelope,
) -> None:
    if retained != expected:
        raise ValueError("durable accepted adjoint result changed")


def _confirm_pathname_revalidation(adapter: _ScratchAdapter) -> None:
    if adapter.pathname_revalidation_count != 2 or not adapter.retained_identities:
        raise OSError("second scratch pathname revalidation did not complete")


def _capture_result_components(
    evidence: tuple[
        G2ObjectiveEvaluationRecord,
        G2CheckpointManifest,
        G2PerCallOperationTrace,
        G2StorageEvidence,
        tuple[G2ReverseStepDigest, ...],
    ],
    envelope: G2AcceptedAdjointEnvelope,
    envelope_bytes: BinaryContent,
) -> tuple[
    G2ObjectiveEvaluationRecord,
    G2CheckpointManifest,
    G2PerCallOperationTrace,
    G2StorageEvidence,
    tuple[G2ReverseStepDigest, ...],
    G2AcceptedAdjointEnvelope,
    Sha256Digest,
]:
    objective, manifest, operation_trace, storage, reverse_digests = evidence
    if (
        envelope.payload.objective is not objective
        or envelope.payload.operation_trace is not operation_trace
    ):
        raise RuntimeError("accepted envelope did not retain the exact result evidence")
    return (
        objective,
        manifest,
        operation_trace,
        storage,
        reverse_digests,
        envelope,
        sha256(envelope_bytes).hexdigest(),
    )


def evaluate_checkpointed_adjoint(
    context: G2OptimizerEvaluatorContext,
    request: G2ObjectiveAdjointRequest | G2CalibrationAdjointRequest,
) -> G2ObjectiveAdjointResult | G2CalibrationAdjointResult:
    trace = context.consume("checkpointed_adjoint")
    if isinstance(request, G2ObjectiveAdjointRequest):
        request = G2ObjectiveAdjointRequest.model_validate(request.model_dump(), strict=True)
    else:
        request = G2CalibrationAdjointRequest.model_validate(request.model_dump(), strict=True)
    adapter = _ScratchAdapter(request.scratch_directory)
    phase: G2AdjointFailurePhase = "scratch_preflight"
    result_components: tuple[
        G2ObjectiveEvaluationRecord,
        G2CheckpointManifest,
        G2PerCallOperationTrace,
        G2StorageEvidence,
        tuple[G2ReverseStepDigest, ...],
        G2AcceptedAdjointEnvelope,
        Sha256Digest,
    ]
    with _AuthorityRollback(context), adapter:
        try:
            schedule = build_checkpoint_schedule(
                request.trajectory_context.grid_size,
                request.trajectory_context.step_count,
                request.checkpoint_policy,
            )
            failure_tracker = _FailurePointTracker(context, trace, schedule)
            adapter.bind_failure_tracker(failure_tracker)
            trace.event("lazy_integrator_construct")
            with failure_tracker.setup(
                "integrator_construction",
                "_CountingIntegrator",
            ):
                integrator = _CountingIntegrator(request, trace, failure_tracker)
            operators = integrator.operators
            with failure_tracker.setup(
                "registry_configuration",
                "_registry_configuration",
            ):
                registry_configuration = _registry_configuration(
                    request,
                    "checkpointed_adjoint",
                )
            with _TrackedRegistryContext(
                context,
                registry_configuration,
                failure_tracker,
            ) as registry:
                phase = "initial_validation"
                failure_tracker.phase = phase
                singleton = failure_tracker.singleton()
                with failure_tracker.computation(
                    "accepted_state_projection",
                    singleton,
                    "operators.project+_canonical_field",
                ):
                    state = _canonical_field(
                        operators.project(request.optimized_initial_field.as_array())
                    )
                trace.allocate("accepted_state")
                with failure_tracker.computation(
                    "accepted_state_registration",
                    singleton,
                    "registry.register_array",
                ):
                    state_token = registry.register_array("accepted_state", state)
                with failure_tracker.computation(
                    "accepted_state_structure",
                    singleton,
                    "_require_structure",
                ):
                    _require_structure(operators, state, request.structure_tolerance)
                with failure_tracker.computation(
                    "accepted_initial_digest",
                    singleton,
                    "_field_digest",
                ):
                    accepted_initial_digest = _field_digest(state)
                if isinstance(request, G2ObjectiveAdjointRequest):
                    with failure_tracker.computation(
                        "initial_enstrophy_validation",
                        singleton,
                        "_direct_enstrophy+target_check",
                    ):
                        initial_enstrophy = _direct_enstrophy(operators, state)
                        target_error = abs(initial_enstrophy - request.target_enstrophy) / max(
                            abs(initial_enstrophy),
                            abs(request.target_enstrophy),
                            1.0e-30,
                        )
                        if target_error > request.structure_tolerance:
                            raise ValueError(
                                "accepted optimizer state is not on the requested "
                                "enstrophy manifold"
                            )

                adapter.mkdir("segment-checkpoints")
                metadata: list[G2RawCheckpointMetadata] = []
                failure_tracker.raw_metadata = metadata
                raw_tokens: dict[StepIndex, _BackingToken] = {}
                scheduled = set(schedule.indices)
                if 0 in scheduled:
                    zero_coordinates = failure_tracker.checkpoint(0)
                    with failure_tracker.computation(
                        "step_zero_metadata",
                        zero_coordinates,
                        "_checkpoint_metadata",
                    ):
                        zero_metadata = _checkpoint_metadata(schedule, 0, state)
                    metadata.append(zero_metadata)
                    trace.allocate("raw_checkpoint_file")
                    with failure_tracker.computation(
                        "step_zero_raw_registration",
                        zero_coordinates,
                        "registry.register_raw_checkpoint",
                    ):
                        zero_raw_token = registry.register_raw_checkpoint(zero_metadata.path)
                    raw_tokens[0] = zero_raw_token
                    adapter.write_registered_checkpoint(
                        zero_metadata.path,
                        state,
                        _CheckpointWriteAuthority(
                            registry,
                            zero_raw_token,
                            state_token,
                            zero_metadata.path,
                        ),
                    )

                phase = "forward_step_write"
                failure_tracker.phase = phase
                for step in range(1, request.trajectory_context.step_count + 1):
                    forward_coordinates = G2ForwardStepCoordinates(
                        coordinate_kind="forward_step",
                        step_index=step,
                    )
                    with failure_tracker.computation(
                        "forward_integrator_step",
                        forward_coordinates,
                        "integrator.step+_canonical_field",
                    ):
                        next_state = _canonical_field(integrator.step(state))
                    trace.forward_steps += 1
                    trace.event("step:forward")
                    trace.allocate("accepted_state")
                    with failure_tracker.computation(
                        "forward_state_registration_replace",
                        forward_coordinates,
                        "registry.replace_array",
                    ):
                        registry.replace_array(state_token, next_state)
                    state = next_state
                    del next_state
                    if step in scheduled:
                        checkpoint_coordinates = failure_tracker.checkpoint(step)
                        with failure_tracker.computation(
                            "forward_checkpoint_metadata",
                            checkpoint_coordinates,
                            "_checkpoint_metadata",
                        ):
                            checkpoint = _checkpoint_metadata(schedule, step, state)
                        metadata.append(checkpoint)
                        trace.allocate("raw_checkpoint_file")
                        with failure_tracker.computation(
                            "forward_raw_registration",
                            checkpoint_coordinates,
                            "registry.register_raw_checkpoint",
                        ):
                            raw_token = registry.register_raw_checkpoint(checkpoint.path)
                        raw_tokens[step] = raw_token
                        adapter.write_registered_checkpoint(
                            checkpoint.path,
                            state,
                            _CheckpointWriteAuthority(
                                registry,
                                raw_token,
                                state_token,
                                checkpoint.path,
                            ),
                        )

                phase = "terminal_validation"
                failure_tracker.phase = phase
                singleton = failure_tracker.singleton()
                with failure_tracker.computation(
                    "terminal_state_structure",
                    singleton,
                    "_require_structure",
                ):
                    _require_structure(operators, state, request.structure_tolerance)
                with failure_tracker.computation(
                    "terminal_state_digest",
                    singleton,
                    "_field_digest",
                ):
                    terminal_digest = _field_digest(state)
                with failure_tracker.computation(
                    "objective_record_construction",
                    singleton,
                    "_objective_record",
                ):
                    objective = _objective_record(request, state, operators)
                with failure_tracker.computation(
                    "terminal_covector_construction",
                    singleton,
                    "_terminal_covector",
                ):
                    incoming_covector = _terminal_covector(request, state, operators)
                with failure_tracker.computation(
                    "terminal_covector_registration",
                    singleton,
                    "registry.register_array",
                ):
                    covector_token = registry.register_array(
                        "current_covector",
                        incoming_covector,
                    )
                with failure_tracker.computation(
                    "terminal_covector_digest",
                    singleton,
                    "_field_digest",
                ):
                    terminal_covector_digest = _field_digest(incoming_covector)
                with failure_tracker.computation(
                    "terminal_covector_snapshot",
                    singleton,
                    "freeze_optimizer_fourier_field",
                ):
                    frozen_terminal_covector = freeze_optimizer_fourier_field(incoming_covector)
                with failure_tracker.computation(
                    "terminal_covector_output_registration",
                    singleton,
                    "registry.register_output",
                ):
                    terminal_covector_output_token = registry.register_output(
                        "terminal_covector_output",
                        frozen_terminal_covector,
                    )
                with failure_tracker.computation(
                    "accepted_state_release",
                    singleton,
                    "registry.release",
                ):
                    registry.release(state_token)
                del state

                phase = "manifest_endpoint_validation"
                failure_tracker.phase = phase
                with failure_tracker.computation(
                    "manifest_construction",
                    singleton,
                    "G2CheckpointManifest.model_construction",
                ):
                    retained_manifest = G2CheckpointManifest(
                        manifest_kind="segment_checkpoint_manifest",
                        trajectory_context_sha256=request.trajectory_context.digest,
                        schedule=schedule,
                        checkpoints=tuple(metadata),
                    )
                failure_tracker.manifest = retained_manifest
                manifest_bytes = retained_manifest.model_dump_json().encode("utf-8")
                adapter.write_atomic(
                    "segment-checkpoints/checkpoint-manifest.json",
                    manifest_bytes,
                )
                with failure_tracker.computation(
                    "manifest_reread_validation",
                    singleton,
                    "_require_manifest_file",
                ):
                    _require_manifest_file(adapter, retained_manifest)
                with failure_tracker.computation(
                    "checkpoint_inventory_validation",
                    singleton,
                    "_require_checkpoint_inventory",
                ):
                    _require_checkpoint_inventory(adapter, schedule)
                with failure_tracker.computation(
                    "checkpoint_registry_validation",
                    singleton,
                    "_checkpoint_registry_barrier",
                ):
                    _checkpoint_registry_barrier(adapter, schedule, registry)

                with failure_tracker.computation(
                    "comparison_buffer_construction",
                    singleton,
                    "_ComparisonBuffer",
                ):
                    comparison_chunk = _ComparisonBuffer(schedule.comparison_chunk_bytes)
                trace.allocate("comparison_chunk")
                with failure_tracker.computation(
                    "comparison_registration",
                    singleton,
                    "registry.register_comparison",
                ):
                    comparison_token = registry.register_comparison(comparison_chunk)
                with failure_tracker.computation(
                    "accepted_replay_projection",
                    singleton,
                    "operators.project+_canonical_field",
                ):
                    accepted_replay = _canonical_field(
                        operators.project(request.optimized_initial_field.as_array())
                    )
                trace.allocate("accepted_initial_replay")
                with failure_tracker.computation(
                    "accepted_replay_registration",
                    singleton,
                    "registry.register_array",
                ):
                    accepted_replay_token = registry.register_array(
                        "accepted_initial_replay",
                        accepted_replay,
                    )
                with failure_tracker.computation(
                    "accepted_replay_digest_validation",
                    singleton,
                    "_field_digest+byte_equality",
                ):
                    if _field_digest(accepted_replay) != accepted_initial_digest:
                        raise ValueError("accepted initial replay digest changed")
                zero_path = _checkpoint_path(0)
                with failure_tracker.computation(
                    "checkpoint_zero_comparison",
                    failure_tracker.checkpoint(0),
                    "adapter.compare_registered_checkpoint+digest_equality",
                ):
                    zero_digest = adapter.compare_registered_checkpoint(
                        zero_path,
                        _CheckpointCompareAuthority(
                            registry,
                            raw_tokens[0],
                            accepted_replay_token,
                            comparison_token,
                            zero_path,
                        ),
                    )
                    if zero_digest != retained_manifest.checkpoints[0].sha256:
                        raise ValueError("checkpoint zero differs from its retained manifest")
                with failure_tracker.computation(
                    "accepted_replay_release",
                    singleton,
                    "registry.release",
                ):
                    registry.release(accepted_replay_token)
                del accepted_replay

                metadata_by_step = {
                    checkpoint.step_index: checkpoint
                    for checkpoint in retained_manifest.checkpoints
                }
                reverse_digest_records: list[G2ReverseStepDigest] = []
                segments = tuple(
                    enumerate(zip(schedule.indices[:-1], schedule.indices[1:], strict=True))
                )
                for segment_ordinal, (left, right) in reversed(segments):
                    trace.segment_left = left
                    trace.segment_right = right
                    trace.reverse_step = None
                    phase = "manifest_endpoint_validation"
                    failure_tracker.phase = phase
                    segment_coordinates = failure_tracker.segment(
                        segment_ordinal,
                        left,
                        right,
                    )
                    with failure_tracker.computation(
                        "segment_history_empty_validation",
                        segment_coordinates,
                        "registry.require_no_segment_history",
                    ):
                        registry.require_no_segment_history()
                    with failure_tracker.computation(
                        "segment_manifest_validation",
                        segment_coordinates,
                        "_require_manifest_file",
                    ):
                        _require_manifest_file(adapter, retained_manifest)
                    left_coordinates = G2SegmentEndpointCoordinates(
                        coordinate_kind="segment_endpoint",
                        segment_ordinal=segment_ordinal,
                        segment_left=left,
                        segment_right=right,
                        endpoint="left",
                        checkpoint_ordinal=segment_ordinal,
                        step_index=left,
                    )
                    with failure_tracker.computation(
                        "checkpoint_load_allocation",
                        left_coordinates,
                        "np.empty",
                    ):
                        left_state = np.empty(
                            (3, schedule.grid_size, schedule.grid_size, schedule.grid_size),
                            dtype=COMPLEX_DTYPE,
                            order="C",
                        )
                    trace.allocate("checkpoint_load")
                    with failure_tracker.computation(
                        "checkpoint_load_registration",
                        left_coordinates,
                        "registry.register_array",
                    ):
                        left_token = registry.register_array("checkpoint_load", left_state)
                    left_path = _checkpoint_path(left)
                    with failure_tracker.computation(
                        "checkpoint_left_read_validation",
                        left_coordinates,
                        "adapter.read_registered_checkpoint+digest_equality",
                    ):
                        left_digest = adapter.read_registered_checkpoint(
                            left_path,
                            left_state,
                            _CheckpointReadAuthority(
                                registry,
                                raw_tokens[left],
                                left_token,
                                left_path,
                            ),
                        )
                        if left_digest != metadata_by_step[left].sha256:
                            raise ValueError("left checkpoint differs from its retained manifest")
                    segment_states = [left_state]
                    segment_tokens = [left_token]
                    phase = "segment_regeneration"
                    failure_tracker.phase = phase
                    for step in range(left, right):
                        regeneration_coordinates = G2RegenerationStepCoordinates(
                            coordinate_kind="regeneration_step",
                            segment_ordinal=segment_ordinal,
                            segment_left=left,
                            segment_right=right,
                            step_index=step,
                            regeneration_ordinal=step - left,
                        )
                        with failure_tracker.computation(
                            "regenerated_integrator_step",
                            regeneration_coordinates,
                            "integrator.step+_canonical_field",
                        ):
                            regenerated = _canonical_field(integrator.step(segment_states[-1]))
                        trace.regenerated_steps += 1
                        trace.event("step:regenerated")
                        trace.allocate("regenerated_state")
                        with failure_tracker.computation(
                            "regenerated_state_registration",
                            regeneration_coordinates,
                            "registry.register_array",
                        ):
                            regenerated_token = registry.register_array(
                                "regenerated_state",
                                regenerated,
                            )
                        segment_states.append(regenerated)
                        segment_tokens.append(regenerated_token)
                        del regenerated, regenerated_token
                    phase = "manifest_endpoint_validation"
                    failure_tracker.phase = phase
                    right_path = _checkpoint_path(right)
                    right_coordinates = G2SegmentEndpointCoordinates(
                        coordinate_kind="segment_endpoint",
                        segment_ordinal=segment_ordinal,
                        segment_left=left,
                        segment_right=right,
                        endpoint="right",
                        checkpoint_ordinal=segment_ordinal + 1,
                        step_index=right,
                    )
                    with failure_tracker.computation(
                        "checkpoint_right_comparison_validation",
                        right_coordinates,
                        "adapter.compare_registered_checkpoint+digest_equality",
                    ):
                        right_digest = adapter.compare_registered_checkpoint(
                            right_path,
                            _CheckpointCompareAuthority(
                                registry,
                                raw_tokens[right],
                                segment_tokens[-1],
                                comparison_token,
                                right_path,
                            ),
                        )
                        if right_digest != metadata_by_step[right].sha256:
                            raise ValueError("right checkpoint differs from its retained manifest")

                    phase = "adjoint_step"
                    failure_tracker.phase = phase
                    for step in range(right - 1, left - 1, -1):
                        trace.reverse_step = step
                        reverse_coordinates = G2ReverseStepCoordinates(
                            coordinate_kind="reverse_step",
                            segment_ordinal=segment_ordinal,
                            segment_left=left,
                            segment_right=right,
                            step_index=step,
                            reverse_ordinal=right - 1 - step,
                        )
                        with failure_tracker.computation(
                            "incoming_covector_digest",
                            reverse_coordinates,
                            "_field_digest",
                        ):
                            incoming_digest = _field_digest(incoming_covector)
                        with failure_tracker.computation(
                            "adjoint_integrator_step",
                            reverse_coordinates,
                            "integrator.step_with_adjoint",
                        ):
                            adjoint_fields, diagnostics = integrator.step_with_adjoint(
                                segment_states[step - left],
                                incoming_covector,
                            )
                        recomputed_terminal, initial_covector = adjoint_fields
                        del adjoint_fields, diagnostics
                        with failure_tracker.computation(
                            "recomputed_endpoint_canonicalization",
                            reverse_coordinates,
                            "_canonical_field",
                        ):
                            recomputed_terminal = _canonical_field(recomputed_terminal)
                        expected_terminal = segment_states[step - left + 1]
                        with failure_tracker.computation(
                            "recomputed_endpoint_byte_equality",
                            reverse_coordinates,
                            "memoryview_byte_equality",
                        ):
                            if memoryview(recomputed_terminal).cast("B") != memoryview(
                                expected_terminal
                            ).cast("B"):
                                raise ValueError(
                                    "adjoint step recomputed a changed accepted endpoint"
                                )
                        with failure_tracker.computation(
                            "initial_covector_canonicalization",
                            reverse_coordinates,
                            "_canonical_field",
                        ):
                            next_covector = _canonical_field(initial_covector)
                        del initial_covector
                        with failure_tracker.computation(
                            "covector_registration_replace",
                            reverse_coordinates,
                            "registry.replace_array",
                        ):
                            registry.replace_array(covector_token, next_covector)
                        incoming_covector = next_covector
                        del next_covector
                        trace.reverse_steps += 1
                        trace.event("step:reverse")
                        with failure_tracker.computation(
                            "reverse_digest_record",
                            reverse_coordinates,
                            "G2ReverseStepDigest.model_construction",
                        ):
                            reverse_digest_records.append(
                                G2ReverseStepDigest(
                                    step_index=step,
                                    recomputed_terminal_sha256=_field_digest(recomputed_terminal),
                                    incoming_covector_sha256=incoming_digest,
                                    initial_covector_sha256=_field_digest(incoming_covector),
                                )
                            )
                        del recomputed_terminal, expected_terminal
                    for release_ordinal, segment_token in enumerate(segment_tokens):
                        release_coordinates = G2SegmentReleaseCoordinates(
                            coordinate_kind="segment_release",
                            segment_ordinal=segment_ordinal,
                            segment_left=left,
                            segment_right=right,
                            released_step_index=left + release_ordinal,
                            release_ordinal=release_ordinal,
                        )
                        with failure_tracker.computation(
                            "segment_token_release",
                            release_coordinates,
                            "registry.release",
                        ):
                            registry.release(segment_token)
                    del segment_tokens, segment_states, left_state
                    trace.reverse_step = None
                    phase = "manifest_endpoint_validation"
                    failure_tracker.phase = phase
                    with failure_tracker.computation(
                        "post_segment_inventory_validation",
                        segment_coordinates,
                        "_require_checkpoint_inventory",
                    ):
                        _require_checkpoint_inventory(adapter, schedule)

                with failure_tracker.computation(
                    "final_segment_history_empty_validation",
                    singleton,
                    "registry.require_no_segment_history",
                ):
                    registry.require_no_segment_history()
                phase = "result_durability"
                failure_tracker.phase = phase
                with failure_tracker.computation(
                    "initial_covector_structure",
                    singleton,
                    "_require_structure",
                ):
                    _require_structure(operators, incoming_covector, request.structure_tolerance)
                trace.allocate("initial_adjoint_covector_snapshot")
                with failure_tracker.computation(
                    "initial_covector_digest",
                    singleton,
                    "_field_digest",
                ):
                    initial_covector_digest = _field_digest(incoming_covector)
                with failure_tracker.computation(
                    "initial_covector_snapshot",
                    singleton,
                    "freeze_optimizer_fourier_field",
                ):
                    frozen_initial_covector = freeze_optimizer_fourier_field(incoming_covector)
                with failure_tracker.computation(
                    "initial_covector_output_registration",
                    singleton,
                    "registry.register_output",
                ):
                    initial_covector_output_token = registry.register_output(
                        "initial_covector_output",
                        frozen_initial_covector,
                    )
                with failure_tracker.computation(
                    "terminal_snapshot_allocation",
                    singleton,
                    "np.empty",
                ):
                    terminal_snapshot = np.empty(
                        (3, schedule.grid_size, schedule.grid_size, schedule.grid_size),
                        dtype=COMPLEX_DTYPE,
                        order="C",
                    )
                trace.allocate("terminal_state_snapshot")
                with failure_tracker.computation(
                    "terminal_reload_registration",
                    singleton,
                    "registry.register_array",
                ):
                    terminal_reload_token = registry.register_array(
                        "terminal_state_reload",
                        terminal_snapshot,
                    )
                terminal_path = _checkpoint_path(request.trajectory_context.step_count)
                terminal_coordinates = failure_tracker.checkpoint(
                    request.trajectory_context.step_count
                )
                with failure_tracker.computation(
                    "terminal_checkpoint_read_validation",
                    terminal_coordinates,
                    "adapter.read_registered_checkpoint+digest_equality",
                ):
                    terminal_snapshot_digest = adapter.read_registered_checkpoint(
                        terminal_path,
                        terminal_snapshot,
                        _CheckpointReadAuthority(
                            registry,
                            raw_tokens[request.trajectory_context.step_count],
                            terminal_reload_token,
                            terminal_path,
                        ),
                    )
                    if terminal_snapshot_digest != terminal_digest:
                        raise ValueError("terminal checkpoint changed before result durability")
                with failure_tracker.computation(
                    "terminal_snapshot_freeze",
                    singleton,
                    "freeze_optimizer_fourier_field",
                ):
                    frozen_terminal = freeze_optimizer_fourier_field(terminal_snapshot)
                with failure_tracker.computation(
                    "terminal_output_registration",
                    singleton,
                    "registry.register_output",
                ):
                    terminal_output_token = registry.register_output(
                        "terminal_state_output",
                        frozen_terminal,
                    )
                with failure_tracker.computation(
                    "terminal_physical_overlap",
                    singleton,
                    "registry.require_terminal_physical_overlap",
                ):
                    registry.require_terminal_physical_overlap(
                        terminal_reload_token,
                        terminal_output_token,
                    )
                with failure_tracker.computation(
                    "terminal_reload_release",
                    singleton,
                    "registry.release",
                ):
                    registry.release(terminal_reload_token)
                del terminal_snapshot

                with failure_tracker.computation(
                    "operation_trace_finalize",
                    singleton,
                    "trace.result",
                ):
                    operation_trace = trace.result(
                        20 * request.trajectory_context.step_count,
                        36 * request.trajectory_context.step_count + 4,
                    )
                with failure_tracker.computation(
                    "storage_evidence",
                    singleton,
                    "registry.storage_evidence",
                ):
                    storage = registry.storage_evidence(schedule)
                with failure_tracker.computation(
                    "accepted_payload_construction",
                    singleton,
                    "_accepted_payload",
                ):
                    payload = _accepted_payload(
                        request,
                        retained_manifest,
                        (
                            objective,
                            operation_trace,
                            context.ledger(),
                            storage,
                            tuple(reverse_digest_records),
                        ),
                        (
                            accepted_initial_digest,
                            terminal_digest,
                            terminal_covector_digest,
                            initial_covector_digest,
                        ),
                    )
                with failure_tracker.computation(
                    "accepted_payload_digest",
                    singleton,
                    "canonical_payload_sha256",
                ):
                    payload_sha = sha256(payload.model_dump_json().encode("utf-8")).hexdigest()
                with failure_tracker.computation(
                    "precleanup_record_construction",
                    singleton,
                    "G2PrecleanupAdjointRecord.model_construction+canonical_json",
                ):
                    precleanup = G2PrecleanupAdjointRecord(
                        lifecycle="precleanup",
                        payload=payload,
                        payload_sha256=payload_sha,
                    )
                    precleanup_bytes = precleanup.model_dump_json().encode("utf-8")
                adapter.write_atomic("adjoint-precleanup.json", precleanup_bytes)
                with failure_tracker.computation(
                    "precleanup_reread_validation",
                    singleton,
                    "adapter.read_small+strict_model_equality",
                ):
                    if (
                        G2PrecleanupAdjointRecord.model_validate_json(
                            adapter.read_small("adjoint-precleanup.json"), strict=True
                        )
                        != precleanup
                    ):
                        raise ValueError("durable precleanup adjoint record changed")

                phase = "cleanup"
                failure_tracker.phase = phase
                final_checkpoint_index = len(retained_manifest.checkpoints) - 1
                for checkpoint_index, checkpoint in enumerate(retained_manifest.checkpoints):
                    if checkpoint_index == 0:
                        lifecycle_instance: G2RecordLifecycleInstance = "checkpoint_unlink_first"
                    elif checkpoint_index == final_checkpoint_index:
                        lifecycle_instance = "checkpoint_unlink_last"
                    else:
                        lifecycle_instance = "checkpoint_unlink_interior"
                    checkpoint_coordinates = failure_tracker.checkpoint(checkpoint.step_index)
                    adapter.note_lifecycle(lifecycle_instance, "before", checkpoint_coordinates)
                    adapter.lifecycle_barrier(lifecycle_instance, "before")
                    adapter.begin_lifecycle_body()
                    adapter.unlink(checkpoint.path)
                    adapter.note_lifecycle(lifecycle_instance, "after", checkpoint_coordinates)
                    adapter.lifecycle_barrier(lifecycle_instance, "after")
                adapter.note_lifecycle("checkpoint_manifest_unlink", "before", singleton)
                adapter.lifecycle_barrier("checkpoint_manifest_unlink", "before")
                adapter.begin_lifecycle_body()
                adapter.unlink("segment-checkpoints/checkpoint-manifest.json")
                adapter.note_lifecycle("checkpoint_manifest_unlink", "after", singleton)
                adapter.lifecycle_barrier("checkpoint_manifest_unlink", "after")
                adapter.note_lifecycle("segment_cleanup_fsync", "before", singleton)
                adapter.lifecycle_barrier("segment_cleanup_fsync", "before")
                adapter.begin_lifecycle_body()
                adapter.sync_directory("segment-checkpoints")
                adapter.note_lifecycle("segment_cleanup_fsync", "after", singleton)
                adapter.lifecycle_barrier("segment_cleanup_fsync", "after")
                for checkpoint in retained_manifest.checkpoints:
                    with failure_tracker.finalization(
                        "raw_token_release",
                        failure_tracker.checkpoint(checkpoint.step_index),
                        "registry.release",
                    ):
                        registry.release(raw_tokens[checkpoint.step_index])
                adapter.note_lifecycle("segment_rmdir", "before", singleton)
                adapter.lifecycle_barrier("segment_rmdir", "before")
                adapter.begin_lifecycle_body()
                adapter.remove_empty_directory("segment-checkpoints")
                adapter.note_lifecycle("segment_rmdir", "after", singleton)
                adapter.lifecycle_barrier("segment_rmdir", "after")
                adapter.note_lifecycle("segment_removal_root_fsync", "before", singleton)
                adapter.lifecycle_barrier("segment_removal_root_fsync", "before")
                adapter.begin_lifecycle_body()
                adapter.sync_root()
                adapter.note_lifecycle("segment_removal_root_fsync", "after", singleton)
                adapter.lifecycle_barrier("segment_removal_root_fsync", "after")
                adapter.note_lifecycle("first_pathname_revalidation", "before", singleton)
                adapter.lifecycle_barrier("first_pathname_revalidation", "before")
                adapter.begin_lifecycle_body()
                adapter.revalidate_pathname()
                adapter.note_lifecycle("first_pathname_revalidation", "after", singleton)
                adapter.lifecycle_barrier("first_pathname_revalidation", "after")
                with failure_tracker.finalization(
                    "comparison_token_release",
                    singleton,
                    "registry.release",
                ):
                    registry.release(comparison_token)
                with failure_tracker.finalization(
                    "covector_token_release",
                    singleton,
                    "registry.release",
                ):
                    registry.release(covector_token)
                del comparison_chunk, incoming_covector
                with failure_tracker.finalization(
                    "pending_output_construction",
                    singleton,
                    "_PendingAdjointOutputs",
                ):
                    pending = _PendingAdjointOutputs(
                        terminal_state=frozen_terminal,
                        terminal_state_token=terminal_output_token,
                        terminal_covector=frozen_terminal_covector,
                        terminal_covector_token=terminal_covector_output_token,
                        initial_covector=frozen_initial_covector,
                        initial_covector_token=initial_covector_output_token,
                    )
                transfer_roles: tuple[_OutputRole, ...] = (
                    "terminal_state_output",
                    "terminal_covector_output",
                    "initial_covector_output",
                )
                with failure_tracker.finalization(
                    "output_transfer_prepare",
                    singleton,
                    "registry.prepare_output_transfers",
                ):
                    registry.prepare_output_transfers(transfer_roles)
                with failure_tracker.finalization(
                    "terminal_state_transfer",
                    singleton,
                    "registry.transfer_output",
                ):
                    registry.transfer_output(
                        pending.terminal_state_token,
                        "terminal_state_output",
                        pending.terminal_state,
                    )
                with failure_tracker.finalization(
                    "terminal_covector_transfer",
                    singleton,
                    "registry.transfer_output",
                ):
                    registry.transfer_output(
                        pending.terminal_covector_token,
                        "terminal_covector_output",
                        pending.terminal_covector,
                    )
                with failure_tracker.finalization(
                    "initial_covector_transfer",
                    singleton,
                    "registry.transfer_output",
                ):
                    registry.transfer_output(
                        pending.initial_covector_token,
                        "initial_covector_output",
                        pending.initial_covector,
                    )
                with failure_tracker.finalization(
                    "output_transfer_completion",
                    singleton,
                    "registry.require_transfers_complete_and_empty",
                ):
                    registry.require_transfers_complete_and_empty()

            _adjoint_finalization_barrier("registry_exit")
            with failure_tracker.finalization(
                "envelope_construction",
                singleton,
                "G2AcceptedAdjointEnvelope.model_construction+canonical_json",
            ):
                envelope = G2AcceptedAdjointEnvelope(
                    lifecycle="accepted",
                    payload=payload,
                    payload_sha256=payload_sha,
                )
                envelope_bytes = envelope.model_dump_json().encode("utf-8")
            _adjoint_finalization_barrier("envelope_construction")
            adapter.write_atomic("adjoint-result.json", envelope_bytes)
            with failure_tracker.finalization(
                "accepted_write_confirmation",
                singleton,
                "accepted_writer_completion",
            ):
                _confirm_accepted_writer(adapter)
            _adjoint_finalization_barrier("accepted_write")
            adapter.note_lifecycle("precleanup_unlink", "before", singleton)
            adapter.lifecycle_barrier("precleanup_unlink", "before")
            adapter.begin_lifecycle_body()
            adapter.unlink("adjoint-precleanup.json")
            adapter.note_lifecycle("precleanup_unlink", "after", singleton)
            adapter.lifecycle_barrier("precleanup_unlink", "after")
            with failure_tracker.finalization(
                "precleanup_removal_confirmation",
                singleton,
                "precleanup_unlink_completion",
            ):
                _confirm_precleanup_removed(adapter)
            _adjoint_finalization_barrier("precleanup_removal")
            adapter.note_lifecycle("final_root_fsync", "before", singleton)
            adapter.lifecycle_barrier("final_root_fsync", "before")
            adapter.begin_lifecycle_body()
            adapter.sync_root()
            adapter.note_lifecycle("final_root_fsync", "after", singleton)
            adapter.lifecycle_barrier("final_root_fsync", "after")
            with failure_tracker.finalization(
                "accepted_fsync_confirmation",
                singleton,
                "final_root_fsync_completion",
            ):
                _confirm_root_fsync(adapter)
            _adjoint_finalization_barrier("accepted_fsync")
            adapter.note_lifecycle("final_inventory", "before", singleton)
            adapter.lifecycle_barrier("final_inventory", "before")
            adapter.begin_lifecycle_body()
            final_inventory = adapter.inventory()
            adapter.note_lifecycle("final_inventory", "after", singleton)
            adapter.lifecycle_barrier("final_inventory", "after")
            with failure_tracker.finalization(
                "final_inventory_confirmation",
                singleton,
                "_confirm_final_inventory",
            ):
                _confirm_final_inventory(final_inventory)
            _adjoint_finalization_barrier("final_inventory")
            adapter.note_lifecycle("accepted_reread", "before", singleton)
            adapter.lifecycle_barrier("accepted_reread", "before")
            adapter.begin_lifecycle_body()
            retained_envelope = G2AcceptedAdjointEnvelope.model_validate_json(
                adapter.read_small("adjoint-result.json"), strict=True
            )
            adapter.note_lifecycle("accepted_reread", "after", singleton)
            adapter.lifecycle_barrier("accepted_reread", "after")
            with failure_tracker.finalization(
                "accepted_reread_confirmation",
                singleton,
                "_confirm_accepted_reread",
            ):
                _confirm_accepted_reread(retained_envelope, envelope)
            _adjoint_finalization_barrier("accepted_reread")
            adapter.note_lifecycle("second_pathname_revalidation", "before", singleton)
            adapter.lifecycle_barrier("second_pathname_revalidation", "before")
            adapter.begin_lifecycle_body()
            adapter.revalidate_pathname()
            adapter.note_lifecycle("second_pathname_revalidation", "after", singleton)
            adapter.lifecycle_barrier("second_pathname_revalidation", "after")
            with failure_tracker.finalization(
                "pathname_revalidation_confirmation",
                singleton,
                "_confirm_pathname_revalidation",
            ):
                _confirm_pathname_revalidation(adapter)
            _adjoint_finalization_barrier("pathname_revalidation")
            with failure_tracker.finalization(
                "result_components_capture",
                singleton,
                "result_components_tuple",
            ):
                result_components = _capture_result_components(
                    (
                        objective,
                        retained_manifest,
                        operation_trace,
                        storage,
                        tuple(reverse_digest_records),
                    ),
                    envelope,
                    envelope_bytes,
                )
        except BaseException as error:
            if not adapter._lifecycle_barrier_failed:
                failure_tracker.mark_lifecycle_failure_during()
            try:
                _write_failure_record(adapter, failure_tracker, error)
            except BaseException as failure_error:
                error.add_note(f"adjoint failure record could not be written: {failure_error}")
            raise

    try:
        _adjoint_finalization_barrier("adapter_exit")
        (
            objective,
            retained_manifest,
            operation_trace,
            storage,
            retained_reverse_digests,
            envelope,
            accepted_file_sha,
        ) = result_components
        _scratch_fault_barrier("capability_eligibility", "before")
        capability = context._reserve_adjoint_capability()
        _scratch_fault_barrier("capability_eligibility", "after")
        frozen_terminal = pending.terminal_state
        frozen_terminal_covector = pending.terminal_covector
        frozen_initial_covector = pending.initial_covector
        result: G2ObjectiveAdjointResult | G2CalibrationAdjointResult
        if isinstance(request, G2ObjectiveAdjointRequest):
            result = G2ObjectiveAdjointResult(
                result_kind="checkpointed_adjoint",
                covector_kind="objective_enstrophy",
                request=request,
                terminal_state=frozen_terminal,
                terminal_covector=frozen_terminal_covector,
                initial_covector=frozen_initial_covector,
                objective=objective,
                checkpoint_manifest=retained_manifest,
                operation_trace=operation_trace,
                storage=storage,
                reverse_steps=retained_reverse_digests,
                accepted_envelope=envelope,
                accepted_file_sha256=accepted_file_sha,
                capability=capability,
            )
        else:
            result = G2CalibrationAdjointResult(
                result_kind="checkpointed_adjoint",
                covector_kind="calibration_probe",
                request=request,
                terminal_state=frozen_terminal,
                terminal_covector=frozen_terminal_covector,
                initial_covector=frozen_initial_covector,
                objective=objective,
                checkpoint_manifest=retained_manifest,
                operation_trace=operation_trace,
                storage=storage,
                reverse_steps=retained_reverse_digests,
                accepted_envelope=envelope,
                accepted_file_sha256=accepted_file_sha,
                capability=capability,
            )
        _adjoint_finalization_barrier("result_construction")
        if (
            result.terminal_state.to_bytes() is not pending.terminal_state.to_bytes()
            or result.terminal_covector.to_bytes() is not pending.terminal_covector.to_bytes()
            or result.initial_covector.to_bytes() is not pending.initial_covector.to_bytes()
        ):
            raise ValueError("adjoint result did not bind its transferred output backing")
        _adjoint_finalization_barrier("immutable_identity_validation")
        _scratch_fault_barrier("capability_registry_insertion", "before")
        context._commit_adjoint_result(result)
        _scratch_fault_barrier("capability_registry_insertion", "after")
        _scratch_fault_barrier("result_handoff", "before")
        _scratch_fault_barrier("result_handoff", "after")
        return result
    except BaseException:
        context._invalidate_current_authority()
        raise
