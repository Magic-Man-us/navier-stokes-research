from __future__ import annotations

import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import zlib
from collections.abc import Generator
from datetime import UTC, datetime
from hashlib import sha1, sha256
from pathlib import Path
from typing import Literal, cast
from unittest.mock import Mock
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

from ns_persistence import g2_adjoint_models as adjoint_models
from ns_persistence.experiments import g2_adjoint_manifold as runner
from ns_persistence.g2_adjoint_models import (
    G2_ADJOINT_ATTEMPT_MARKER_PATH,
    G2_ADJOINT_AUTHORIZATION_REF,
    G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER,
    G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS,
    G2_ADJOINT_AUTHORIZATION_TAG_NAME,
    G2_ADJOINT_AUTHORIZATION_TAGGER,
    G2_ADJOINT_CHECKPOINT_DIRECTORY,
    G2_ADJOINT_CONFIG_FILENAME,
    G2_ADJOINT_EPSILONS,
    G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
    G2_ADJOINT_H1_LENGTHS,
    G2_ADJOINT_LEDGER_FILENAME,
    G2_ADJOINT_PREREGISTRATION_LOCKS,
    G2_ADJOINT_PRIMARY_EPSILON,
    G2_ADJOINT_PRIMARY_SOURCE_LOCKS,
    G2_ADJOINT_PRODUCTION_COMMAND,
    G2_ADJOINT_PRODUCTION_ROOT,
    G2_ADJOINT_PYCACHE_PREFIX,
    G2_ADJOINT_PYTHON_EXECUTABLE,
    G2_ADJOINT_REPORT_FILENAME,
    G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    G2_ADJOINT_SCHEDULES,
    G2_ADJOINT_STAGING_DIRECTORY_PREFIX,
    G2_ADJOINT_UV_CACHE_DIRECTORY,
    G2_ADJOINT_UV_EXECUTABLE,
    G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
    G2_ADJOINT_V1_AUTHORIZATION_REF,
    G2_ADJOINT_V1_PRODUCTION_COMMIT,
    G2_ADJOINT_V1_TAG_OBJECT_ID,
    G2_ADJOINT_VIRTUAL_ENV,
    G2AdjointArchivedStructureRetention,
    G2AdjointAttemptMarker,
    G2AdjointAuthorizationAvailableProjectedGradient,
    G2AdjointAuthorizationEvidence,
    G2AdjointAuthorizationManifest,
    G2AdjointAuthorizationPhysicalArchiveMember,
    G2AdjointAuthorizationRawContaminationArchiveMember,
    G2AdjointAuthorizationSourceFile,
    G2AdjointAuthorizationUnavailableProjectedGradient,
    G2AdjointConfig,
    G2AdjointFileDigest,
    G2AdjointFinalLiteralAuthority,
    G2AdjointFinalLiteralCandidate,
    G2AdjointGitStatusEntry,
    G2AdjointGitStatusSnapshot,
    G2AdjointLedgerDocument,
    G2AdjointLedgerRow,
    G2AdjointPayload,
    G2AdjointProcessEvidence,
    G2AdjointProvenance,
    G2AdjointReport,
    G2AdjointRunLedgerRow,
    G2AdjointScientificEvidence,
    G2AdjointSourceSnapshot,
    G2AdjointStructureCoordinate,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    ArtifactPath,
    FourierVelocityField,
    G2AdjointArchiveMemberDisposition,
    G2AdjointAvailabilityStatus,
    G2AdjointDirectionRole,
    G2AdjointLengthScale,
    G2AdjointPairingKind,
    G2AdjointRunId,
    G2AdjointRunStatus,
    G2AdjointStructureArchiveRole,
    G2AdjointStructureRole,
    GatePassedFlag,
    Sha256Digest,
)

AUTHORIZATION_COMMIT_EPOCH = 1_788_431_311
AUTHORIZATION_AMENDMENT_6_PATH = "private-plans/g2-adjoint-manifold-gate-amendment-6.md"
AUTHORIZATION_AMENDMENT_7_PATH = "private-plans/g2-adjoint-manifold-gate-amendment-7.md"
AUTHORIZATION_AMENDMENT_8_PATH = "private-plans/g2-adjoint-manifold-gate-amendment-8.md"
AUTHORIZATION_FINAL_LITERALS_PATH: Literal[
    "private-plans/g2-adjoint-manifold-v2-final-literals.md"
] = "private-plans/g2-adjoint-manifold-v2-final-literals.md"
type _AuthorizationFinalPlanMutation = Literal[
    "final_path_a6",
    "final_path_a7",
    "source_omit_a6",
    "source_omit_a7",
    "source_omit_a8",
    "locks_omit_a6",
    "locks_omit_a7",
    "locks_omit_a8",
    "locks_duplicate_a6",
    "locks_duplicate_a7",
    "locks_duplicate_a8",
    "locks_reverse_a6_a7",
    "locks_reverse_a7_a8",
]
type _V1PreservedFileMutation = Literal[
    "byte_change",
    "length_change",
    "removal",
    "symlink",
]
type _V1IdentityMutation = Literal[
    "absent_ref",
    "moved_ref",
    "lightweight_tag",
    "wrong_peel",
    "raw_tag",
    "f1",
    "m1",
    "closure_digest",
    "historical_empty_directory",
    "historical_regular_file",
    "historical_dangling_symlink",
]
type _SignedV1PreservationMutation = Literal[
    "production_commit",
    "evidence_commit",
    "final_literals_path",
    "final_literals_digest",
    "final_literals_payload_digest",
    "final_literals_payload_length",
    "manifest_digest",
    "authorization_ref",
    "authorization_tag_name",
    "tag_object_id",
    "raw_tag_digest",
    "source_closure_count",
    "source_closure_digest",
    "historical_staging_path",
    "preserved_files",
]
type _StagingProvenanceMutation = Literal[
    "foreign_prefix",
    "empty_suffix",
    "nested",
    "absolute",
    "missing_entry",
    "extra_entry",
    "wrong_filename",
    "wrong_status",
    "rename_source",
    "preflight_extra",
    "prepublication_extra",
    "final_extra_output",
    "final_extra_marker_prefix",
]
type _AuthorizationRejectionLocus = Literal[
    "final_literals_amendment_path",
    "source closure path sequence drifted",
    "effective-plan lock order drifted",
]
type _AuthorizationCommandRuntimeMutation = Literal[
    "working_directory",
    "operator_launcher",
    "python_executable",
    "argv_suffix",
    "orig_argv_suffix",
    "module",
    "output_path",
    "python_version",
    "numpy_version",
    "pydantic_version",
    "project_version",
    "numerical_thread_environment",
    "virtual_environment",
    "uv_cache_directory",
    "uv_executable",
    "uv_run_recursion_depth",
    "python_dont_write_bytecode",
    "python_pycache_prefix",
    "requested_worker_count",
    "effective_worker_count",
    "platform_identifier",
    "machine_identifier",
    "runtime_git_object_format",
    "manifest_git_object_format",
]
type _FinalLiteralManifestFieldFamily = Literal[
    "production_command",
    "runtime",
    "git_precondition",
    "artifact_path",
    "artifact_role",
    "availability",
    "fixture_member",
    "result_member",
    "structure_mapping",
    "ledger_row",
    "ledger_count",
    "run_row",
    "scope",
]
AUTHORIZATION_CANDIDATE_SOURCE_CLOSURE_PATHS = G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS

type _AuthorizationArchiveMember = (
    G2AdjointAuthorizationPhysicalArchiveMember
    | G2AdjointAuthorizationRawContaminationArchiveMember
)
type _AuthorizationAvailability = (
    G2AdjointAuthorizationAvailableProjectedGradient
    | G2AdjointAuthorizationUnavailableProjectedGradient
)
type _AvailabilityRow = tuple[G2AdjointAvailabilityStatus, G2AdjointAvailabilityStatus]
type _AvailabilityMatrix = tuple[_AvailabilityRow, _AvailabilityRow, _AvailabilityRow]

_AVAILABLE = G2AdjointAvailabilityStatus.AVAILABLE
_UNAVAILABLE = G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO
MIXED_AVAILABILITY_MATRICES: tuple[
    _AvailabilityMatrix,
    _AvailabilityMatrix,
    _AvailabilityMatrix,
] = (
    ((_AVAILABLE, _UNAVAILABLE), (_UNAVAILABLE, _AVAILABLE), (_UNAVAILABLE, _UNAVAILABLE)),
    ((_UNAVAILABLE, _AVAILABLE), (_UNAVAILABLE, _UNAVAILABLE), (_AVAILABLE, _UNAVAILABLE)),
    ((_UNAVAILABLE, _UNAVAILABLE), (_AVAILABLE, _UNAVAILABLE), (_UNAVAILABLE, _AVAILABLE)),
)


def _field(operators: SpectralOperators) -> np.ndarray:
    field = np.zeros(operators.velocity_shape, dtype=np.complex128)
    field[0, 0, 1, 0] = -0.5j
    field[0, 0, -1, 0] = 0.5j
    return np.asarray(field, dtype=np.complex128, order="C")


def _process(repository_root: Path | None = None) -> G2AdjointProcessEvidence:
    del repository_root
    executable = G2_ADJOINT_PYTHON_EXECUTABLE
    arguments = ("--output-directory", G2_ADJOINT_CHECKPOINT_DIRECTORY)
    return G2AdjointProcessEvidence(
        working_directory=G2_ADJOINT_PRODUCTION_ROOT,
        python_executable=executable,
        original_argv=(
            executable,
            "-m",
            "ns_persistence.experiments.g2_adjoint_manifold",
            *arguments,
        ),
        process_argv=("g2_adjoint_manifold.py", *arguments),
        uv_executable=G2_ADJOINT_UV_EXECUTABLE,
        uv_run_recursion_depth=G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
    )


def _replay_process() -> G2AdjointProcessEvidence:
    executable = G2_ADJOINT_PYTHON_EXECUTABLE
    arguments = ("--replay-checkpoint", G2_ADJOINT_CHECKPOINT_DIRECTORY)
    return G2AdjointProcessEvidence(
        working_directory=G2_ADJOINT_PRODUCTION_ROOT,
        python_executable=executable,
        original_argv=(
            executable,
            "-m",
            "ns_persistence.experiments.g2_adjoint_manifold",
            *arguments,
        ),
        process_argv=("g2_adjoint_manifold.py", *arguments),
        uv_executable=G2_ADJOINT_UV_EXECUTABLE,
        uv_run_recursion_depth=G2_ADJOINT_UV_RUN_RECURSION_DEPTH,
    )


def _ledger(status: G2AdjointRunStatus) -> G2AdjointLedgerDocument:
    config = runner.frozen_g2_adjoint_config()
    rows = (G2AdjointLedgerRow(row_id="report:status", value=status.value, margin=None),)
    run_rows = tuple(
        G2AdjointRunLedgerRow(
            run_id=integration.run_id,
            rung="G2-Gate8B",
            initial_enstrophy=100.0,
            final_time=integration.final_time,
            viscosity=integration.viscosity,
            grid_size=integration.grid_size,
            time_step=integration.time_step,
            dealias_convention=config.dealias_convention,
            optimizer="none",
            iterations=0,
            wall_time=1.0,
            terminal_enstrophy=90.0,
            normalized_terminal_enstrophy=0.09,
            status=status,
        )
        for integration in config.integrations
    )
    return G2AdjointLedgerDocument(
        schema_version="g2-adjoint-manifold-ledger-v2",
        rows=rows,
        run_rows=(run_rows[0], run_rows[1], run_rows[2]),
        status=status,
    )


def _assert_schedule_local_availability_graph(
    graph: runner.G2AdjointNumericalGraph,
    evidence: G2AdjointScientificEvidence,
    ledger: G2AdjointLedgerDocument,
    expected: _AvailabilityMatrix,
    baseline: _RetainedReplayCheckpoint,
) -> None:
    ledger_ids = tuple(item.row_id for item in ledger.rows)
    baseline_evidence = baseline.report.payload.evidence
    baseline_ledger_ids = tuple(item.row_id for item in baseline.report.payload.ledger.rows)
    for schedule, expected_row in zip(graph.schedules, expected, strict=True):
        run_id = schedule.integration.run_id
        baseline_schedule = next(
            item for item in baseline.graph.schedules if item.integration.run_id == run_id
        )
        observed = tuple(item.availability.availability for item in schedule.geometries)
        assert observed == expected_row
        available_count = sum(
            status is G2AdjointAvailabilityStatus.AVAILABLE for status in expected_row
        )
        unavailable_roles = {
            geometry.availability.direction_role
            for geometry, status in zip(
                baseline_schedule.geometries,
                expected_row,
                strict=True,
            )
            if status is G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO
        }
        unavailable_direction_ids = {
            geometry.normalized.evidence.direction_id
            for geometry, status in zip(
                baseline_schedule.geometries,
                expected_row,
                strict=True,
            )
            if status is G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO
            and geometry.normalized is not None
        }
        schedule_structures = tuple(
            item for item in evidence.structures if item.coordinate.schedule_run_id == run_id
        )
        baseline_structures = tuple(
            item
            for item in baseline_evidence.structures
            if item.coordinate.schedule_run_id == run_id
        )
        expected_structures = tuple(
            item
            for item in baseline_structures
            if item.coordinate.direction_id not in unavailable_direction_ids
        )
        schedule_results = tuple(
            item
            for item in schedule_structures
            if isinstance(item.retention, G2AdjointArchivedStructureRetention)
            and item.retention.archive_role is G2AdjointStructureArchiveRole.RESULTS
        )
        assert len(schedule_structures) == (
            10 * schedule.integration.step_count + 31 + 11 * available_count
        )
        assert len(schedule_results) == 30 + 11 * available_count
        assert tuple(item.structure_id for item in schedule_structures) == tuple(
            item.structure_id for item in expected_structures
        )
        run_token = runner._member_token(run_id)
        actual_result_names = tuple(
            name for name, _, _ in graph.result_members if name.startswith(f"{run_token}_")
        )
        baseline_result_names = tuple(
            name for name, _, _ in baseline.graph.result_members if name.startswith(f"{run_token}_")
        )
        assert actual_result_names == tuple(
            name
            for name in baseline_result_names
            if not any(direction_id in name for direction_id in unavailable_direction_ids)
        )
        assert (
            tuple(
                item.retention.member_name
                for item in schedule_structures
                if isinstance(item.retention, G2AdjointArchivedStructureRetention)
                and item.retention.archive_role is G2AdjointStructureArchiveRole.RESULTS
            )
            == actual_result_names
        )
        expected_directions = (
            schedule.raw_direction.evidence.direction_id,
            *(
                geometry.normalized.evidence.direction_id
                for geometry in schedule.geometries
                if geometry.normalized is not None
            ),
        )
        assert (
            tuple(
                item.direction_id
                for item in evidence.normalized_directions
                if item.schedule_run_id == run_id
            )
            == expected_directions
        )
        assert (
            tuple(
                item.direction_id for item in evidence.retractions if item.schedule_run_id == run_id
            )
            == expected_directions
        )
        schedule_riesz = tuple(
            item for item in evidence.riesz_identities if item.schedule_run_id == run_id
        )
        baseline_riesz = tuple(
            item for item in baseline_evidence.riesz_identities if item.schedule_run_id == run_id
        )
        expected_riesz = tuple(
            item for item in baseline_riesz if item.direction_role not in unavailable_roles
        )
        assert tuple(item.gate_id for item in schedule_riesz) == tuple(
            item.gate_id for item in expected_riesz
        )
        assert len(schedule_riesz) == 2 * (1 + available_count)
        schedule_retractions = tuple(
            item for item in evidence.retractions if item.schedule_run_id == run_id
        )
        baseline_retractions = tuple(
            item for item in baseline_evidence.retractions if item.schedule_run_id == run_id
        )
        expected_retractions = tuple(
            item for item in baseline_retractions if item.direction_role not in unavailable_roles
        )
        assert tuple(item.gate_id for item in schedule_retractions) == tuple(
            item.gate_id for item in expected_retractions
        )
        schedule_differences = tuple(
            item for item in evidence.finite_differences if item.schedule_run_id == run_id
        )
        baseline_differences = tuple(
            item for item in baseline_evidence.finite_differences if item.schedule_run_id == run_id
        )
        expected_differences = tuple(
            item for item in baseline_differences if item.direction_role not in unavailable_roles
        )
        assert tuple(item.gate_id for item in schedule_differences) == tuple(
            item.gate_id for item in expected_differences
        )
        assert len(schedule_differences) == 4 + available_count
        removed_structure_ids = {
            f"gate:structure:{item.structure_id}"
            for item in baseline_structures
            if item.coordinate.direction_id in unavailable_direction_ids
        }
        removed_riesz_ids = {
            f"gate:{item.gate_id}"
            for item in baseline_riesz
            if item.direction_role in unavailable_roles
        }
        removed_retraction_ids = {
            row_id
            for item in baseline_retractions
            if item.direction_role in unavailable_roles
            for row_id in (
                f"gate:{item.analytic_derivative.gate_id}",
                *(f"gate:{endpoint.gate_id}" for endpoint in item.endpoints),
                *(
                    (
                        f"gate:{sample.gate_id}"
                        if sample.epsilon == G2_ADJOINT_PRIMARY_EPSILON
                        else f"diagnostic:{sample.gate_id}"
                    )
                    for sample in item.centered_derivatives
                ),
                f"gate:{item.gate_id}",
            )
        }
        removed_difference_ids = {
            row_id
            for item in baseline_differences
            if item.direction_role in unavailable_roles
            for row_id in (
                *(
                    (
                        f"gate:{sample.gate_id}"
                        if sample.epsilon == G2_ADJOINT_PRIMARY_EPSILON
                        else f"diagnostic:{sample.gate_id}"
                    )
                    for sample in item.samples
                ),
                f"gate:{item.gate_id}",
            )
        }
        removed_ledger_ids = (
            removed_structure_ids
            | removed_riesz_ids
            | removed_retraction_ids
            | removed_difference_ids
        )
        expected_schedule_ledger = tuple(
            row_id
            for row_id in baseline_ledger_ids
            if run_id in row_id and row_id not in removed_ledger_ids
        )
        assert tuple(row_id for row_id in ledger_ids if run_id in row_id) == (
            expected_schedule_ledger
        )
        for geometry, status in zip(schedule.geometries, expected_row, strict=True):
            availability_row = f"availability:{run_id}:{geometry.availability.direction_role.value}"
            assert availability_row in ledger_ids
            assert (geometry.normalized is not None) is (
                status is G2AdjointAvailabilityStatus.AVAILABLE
            )


class _RetainedReplayCheckpoint(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", frozen=True)

    checkpoint: Path
    marker_path: Path
    authorization_repository: Path
    authorization: G2AdjointAuthorizationEvidence
    final_literal_authority: G2AdjointFinalLiteralAuthority
    graph: runner.G2AdjointNumericalGraph
    report: G2AdjointReport


class _PublishedReplayCheckpoint(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", frozen=True)

    checkpoint: Path
    marker_path: Path
    repository: Path
    historical_staging: Path
    report: G2AdjointReport
    replayed: G2AdjointReport


def _test_git(
    repository: Path,
    arguments: tuple[str, ...],
    stdin: bytes = b"",
    environment: dict[str, str] | None = None,
) -> bytes:
    completed = subprocess.run(
        ("git", "-C", repository.as_posix(), *arguments),
        check=True,
        capture_output=True,
        input=stdin,
        env=environment,
    )
    return completed.stdout


def _authorization_source_closure(
    repository: Path,
    final_literals_amendment: bytes,
) -> tuple[G2AdjointAuthorizationSourceFile, ...]:
    for path in AUTHORIZATION_CANDIDATE_SOURCE_CLOSURE_PATHS:
        destination = repository.joinpath(*Path(path).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path == AUTHORIZATION_FINAL_LITERALS_PATH:
            destination.write_bytes(final_literals_amendment)
        else:
            source = runner.PROJECT_ROOT.joinpath(*Path(path).parts)
            os.link(source, destination)
    return tuple(
        G2AdjointAuthorizationSourceFile(
            path=path,
            sha256=sha256(repository.joinpath(*Path(path).parts).read_bytes()).hexdigest(),
        )
        for path in AUTHORIZATION_CANDIDATE_SOURCE_CLOSURE_PATHS
    )


def _authorization_manifest(
    repository: Path,
    target_commit: str,
    graph: runner.G2AdjointNumericalGraph,
    evidence: G2AdjointScientificEvidence,
    ledger: G2AdjointLedgerDocument,
    candidate: G2AdjointFinalLiteralCandidate,
    final_literals_sha256: Sha256Digest,
) -> G2AdjointAuthorizationManifest:
    source_closure = tuple(
        G2AdjointAuthorizationSourceFile(
            path=path,
            sha256=sha256(repository.joinpath(*Path(path).parts).read_bytes()).hexdigest(),
        )
        for path in AUTHORIZATION_CANDIDATE_SOURCE_CLOSURE_PATHS
    )
    assert candidate.literal_graph.ledger_row_ids == tuple(item.row_id for item in ledger.rows)
    return G2AdjointAuthorizationManifest.from_final_literals(
        target_commit,
        source_closure,
        candidate,
        final_literals_sha256,
    )


def _phase_safe_final_literals(
    candidate: G2AdjointFinalLiteralCandidate,
) -> tuple[bytes, G2AdjointFinalLiteralAuthority]:
    compiled_identity = (
        adjoint_models.G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256,
        adjoint_models.G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256,
        adjoint_models.G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH,
    )
    if all(item is not None for item in compiled_identity):
        authority = runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY
        if authority is None:
            raise AssertionError("compiled Gate 8B authority is unavailable to test setup")
        amendment_path = runner.PROJECT_ROOT.joinpath(*Path(authority.path).parts)
        if amendment_path.is_symlink() or not amendment_path.is_file():
            raise AssertionError("compiled Gate 8B final literals are unavailable to test setup")
        amendment = amendment_path.read_bytes()
        if sha256(amendment).hexdigest() != authority.amendment_sha256:
            raise AssertionError("compiled Gate 8B final-literal bytes drifted in test setup")
        strict_candidate = runner.load_g2_adjoint_final_literals(runner.PROJECT_ROOT)
        if strict_candidate.canonical_json_line() != candidate.canonical_json_line():
            raise AssertionError("compiled Gate 8B final literals differ from projected candidate")
        return amendment, authority
    if any(item is not None for item in compiled_identity):
        raise AssertionError(
            "Gate 8B compiled final-literal constants are only partially populated"
        )
    payload = candidate.canonical_json_line()
    amendment = b"```json\n" + payload + b"```\n"
    return amendment, G2AdjointFinalLiteralAuthority(
        path=AUTHORIZATION_FINAL_LITERALS_PATH,
        amendment_sha256=sha256(amendment).hexdigest(),
        payload_sha256=sha256(payload).hexdigest(),
        payload_length=len(payload),
    )


def _authorization_repository(
    repository: Path,
    graph: runner.G2AdjointNumericalGraph,
    evidence: G2AdjointScientificEvidence,
    ledger: G2AdjointLedgerDocument,
) -> tuple[G2AdjointAuthorizationEvidence, G2AdjointFinalLiteralAuthority]:
    repository.mkdir()
    _test_git(repository, ("init", "--quiet"))
    _test_git(repository, ("config", "user.name", "Gate 8B Test"))
    _test_git(repository, ("config", "user.email", "gate8b-test@invalid"))
    candidate = runner.project_g2_adjoint_final_literal_candidate(
        runner.frozen_g2_adjoint_config(),
        graph,
        evidence,
    )
    final_literals_amendment, authority = _phase_safe_final_literals(candidate)
    _authorization_source_closure(repository, final_literals_amendment)
    _test_git(repository, ("add", "--all"))
    environment = os.environ.copy()
    environment["GIT_AUTHOR_DATE"] = f"@{AUTHORIZATION_COMMIT_EPOCH} +0000"
    environment["GIT_COMMITTER_DATE"] = f"@{AUTHORIZATION_COMMIT_EPOCH} +0000"
    _test_git(
        repository,
        ("commit", "--quiet", "-m", "authorization target"),
        environment=environment,
    )
    target_commit = _test_git(repository, ("rev-parse", "HEAD")).decode().strip()
    raw_v1_commit = _test_git(
        runner.PROJECT_ROOT,
        ("cat-file", "commit", G2_ADJOINT_V1_PRODUCTION_COMMIT),
    )
    assert (
        _test_git(
            repository,
            ("hash-object", "-w", "-t", "commit", "--stdin"),
            stdin=raw_v1_commit,
        )
        .decode()
        .strip()
        == G2_ADJOINT_V1_PRODUCTION_COMMIT
    )
    raw_v1_tag = _test_git(runner.PROJECT_ROOT, ("cat-file", "tag", G2_ADJOINT_V1_TAG_OBJECT_ID))
    assert (
        _test_git(repository, ("hash-object", "-w", "-t", "tag", "--stdin"), stdin=raw_v1_tag)
        .decode()
        .strip()
        == G2_ADJOINT_V1_TAG_OBJECT_ID
    )
    _test_git(
        repository,
        ("update-ref", G2_ADJOINT_V1_AUTHORIZATION_REF, G2_ADJOINT_V1_TAG_OBJECT_ID),
    )
    manifest = _authorization_manifest(
        repository,
        target_commit,
        graph,
        evidence,
        ledger,
        candidate,
        authority.amendment_sha256,
    )
    raw_tag = manifest.raw_tag_bytes(AUTHORIZATION_COMMIT_EPOCH)
    tag_object_id = _test_git(repository, ("mktag", "--strict"), stdin=raw_tag).decode().strip()
    _test_git(
        repository,
        (
            "update-ref",
            G2_ADJOINT_AUTHORIZATION_REF,
            tag_object_id,
            "0" * 40,
        ),
    )
    _test_git(repository, ("checkout", "--quiet", "--detach", target_commit))
    original_cwd = Path.cwd()
    original_authority = runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    os.chdir(repository)
    runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY = authority
    try:
        authorization_evidence = runner.observe_g2_adjoint_external_authorization(
            runner._G2AdjointAuthorizationObservationRequest(
                repository_root=repository,
            )
        )
        return authorization_evidence, authority
    finally:
        runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY = original_authority
        os.chdir(original_cwd)


def _observe_authorization(
    repository: Path,
    owned_paths: tuple[ArtifactPath, ...],
) -> G2AdjointAuthorizationEvidence:
    original_cwd = Path.cwd()
    os.chdir(repository)
    try:
        return runner.observe_g2_adjoint_external_authorization(
            runner._G2AdjointAuthorizationObservationRequest(
                repository_root=repository,
                owned_paths=owned_paths,
            )
        )
    finally:
        os.chdir(original_cwd)


def _write_raw_tag_object(repository: Path, raw_tag: bytes) -> str:
    loose_bytes = f"tag {len(raw_tag)}\0".encode("ascii") + raw_tag
    object_id = sha1(loose_bytes, usedforsecurity=False).hexdigest()
    git_directory = Path(_test_git(repository, ("rev-parse", "--git-dir")).decode().strip())
    if not git_directory.is_absolute():
        git_directory = repository / git_directory
    object_path = git_directory / "objects" / object_id[:2] / object_id[2:]
    object_path.parent.mkdir(parents=True, exist_ok=True)
    object_path.write_bytes(zlib.compress(loose_bytes))
    return object_id


def _set_authorization_ref(repository: Path, object_id: str) -> None:
    _test_git(
        repository,
        ("update-ref", G2_ADJOINT_AUTHORIZATION_REF, object_id),
    )


def _write_authorization_ref_unchecked(repository: Path, object_id: str) -> None:
    git_directory = Path(_test_git(repository, ("rev-parse", "--git-common-dir")).decode().strip())
    if not git_directory.is_absolute():
        git_directory = repository / git_directory
    ref_path = git_directory.joinpath(*Path(G2_ADJOINT_AUTHORIZATION_REF).parts)
    ref_path.parent.mkdir(parents=True, exist_ok=True)
    ref_path.write_text(f"{object_id}\n", encoding="ascii")


def _set_v1_authorization_ref(repository: Path, object_id: str) -> None:
    _test_git(
        repository,
        ("update-ref", G2_ADJOINT_V1_AUTHORIZATION_REF, object_id),
    )


def _copy_authorized_repository_without_v2_artifacts(
    retained: _RetainedReplayCheckpoint,
    repository: Path,
) -> None:
    shutil.copytree(retained.authorization_repository, repository, copy_function=os.link)
    shutil.rmtree(repository / retained.checkpoint.name)
    (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).unlink()


def _assert_v1_mutation_rejected_after_marker_before_science(
    repository: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    staging_builder = Mock(side_effect=AssertionError("staging reached after v1 drift"))
    support_builder = Mock(side_effect=AssertionError("support hashing reached after v1 drift"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached after v1 drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", lambda *_: True)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_support_artifacts", support_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)

    with pytest.raises(RuntimeError):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    assert marker.is_file()
    assert not marker.is_symlink()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )
    staging_builder.assert_not_called()
    support_builder.assert_not_called()
    numerical_builder.assert_not_called()


def _raw_tag_with_source_closure(
    authorization: G2AdjointAuthorizationEvidence,
    source_closure: tuple[G2AdjointAuthorizationSourceFile, ...],
) -> bytes:
    document = authorization.raw_tag.manifest.model_dump(mode="json")
    document["source_closure"] = tuple(item.model_dump(mode="json") for item in source_closure)
    document["source_closure_sha256"] = sha256(
        G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER.dump_json(source_closure)
    ).hexdigest()
    return _raw_tag_with_manifest_document(authorization, document)


def _raw_tag_with_manifest_document(
    authorization: G2AdjointAuthorizationEvidence,
    document: dict[str, object],
) -> bytes:
    message = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return (
        authorization.raw_tag.raw_tag_bytes.split(b"\n\n", maxsplit=1)[0]
        + b"\n\n"
        + message
        + b"\n"
    )


def _valid_drifted_authorization_tag(
    repository: Path,
    authorization: G2AdjointAuthorizationEvidence,
) -> str:
    document = authorization.raw_tag.manifest.model_dump()
    runtime = cast(dict[str, object], document["runtime_locks"])
    runtime["platform_identifier"] = f"{runtime['platform_identifier']}-hostile"
    manifest = G2AdjointAuthorizationManifest.model_validate(document, strict=True)
    return _write_raw_tag_object(
        repository,
        manifest.raw_tag_bytes(AUTHORIZATION_COMMIT_EPOCH),
    )


def _retained_checkpoint_from_graph(
    temporary: Path,
    config: G2AdjointConfig,
    graph: runner.G2AdjointNumericalGraph,
    computation: runner.G2AdjointScientificComputation,
    authorization_seed: _RetainedReplayCheckpoint | None = None,
) -> _RetainedReplayCheckpoint:
    temporary.mkdir(parents=True, exist_ok=True)
    verdict = runner.build_g2_adjoint_verdict(computation.evidence)
    status = G2AdjointRunStatus.PASSED if verdict.passed else G2AdjointRunStatus.FAILED
    ledger = runner.build_g2_adjoint_ledger(
        config,
        computation.evidence,
        verdict,
        status,
        computation.wall_times,
    )
    authorization_repository = temporary / "authorization-repository"
    if authorization_seed is None:
        authorization, final_literal_authority = _authorization_repository(
            authorization_repository,
            graph,
            computation.evidence,
            ledger,
        )
    else:
        shutil.copytree(
            authorization_seed.authorization_repository,
            authorization_repository,
        )
        shutil.rmtree(authorization_repository / authorization_seed.checkpoint.name)
        (authorization_repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).unlink()
        authorization = authorization_seed.authorization
        final_literal_authority = authorization_seed.final_literal_authority
    process = _process(authorization_repository)
    marker_path = authorization_repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker_path.parent.mkdir(parents=True, exist_ok=True)
    marker = runner.create_g2_adjoint_attempt_marker(
        marker_path,
        datetime(2026, 9, 3, tzinfo=UTC),
        process,
    )
    marker_entry = G2AdjointGitStatusEntry(
        index_status="?",
        worktree_status="?",
        path=G2_ADJOINT_ATTEMPT_MARKER_PATH,
        source_path=None,
    )
    retained_status = G2AdjointGitStatusSnapshot.from_entries((marker_entry,))
    retained_snapshot = G2AdjointSourceSnapshot(
        git_revision=authorization.observation.target_commit,
        branch_or_detached="HEAD",
        tags=(G2_ADJOINT_AUTHORIZATION_TAG_NAME,),
        git_status=retained_status,
        source_closure=tuple(
            G2AdjointFileDigest.model_validate(item.model_dump(), strict=True)
            for item in authorization.raw_tag.manifest.source_closure
        ),
    )
    checkpoint = authorization_repository / (
        f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}retained-replay"
    )
    checkpoint.mkdir()
    runner.write_g2_adjoint_metadata(checkpoint, config, ledger)
    archives = (
        runner.write_canonical_g2_adjoint_archive(
            checkpoint / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            "fixtures",
            f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
            graph.fixture_members,
        ),
        runner.write_canonical_g2_adjoint_archive(
            checkpoint / G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
            "results",
            f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
            graph.result_members,
        ),
    )
    gate8a_dependency, _ = runner.load_and_verify_gate8a_fixture_dependency(runner.PROJECT_ROOT)
    staged_entries = tuple(
        G2AdjointGitStatusEntry(
            index_status="?",
            worktree_status="?",
            path=f"{checkpoint.name}/{name}",
            source_path=None,
        )
        for name in (
            G2_ADJOINT_CONFIG_FILENAME,
            G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            G2_ADJOINT_LEDGER_FILENAME,
            G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        )
    )
    final_snapshot = G2AdjointSourceSnapshot(
        git_revision=retained_snapshot.git_revision,
        branch_or_detached=retained_snapshot.branch_or_detached,
        tags=retained_snapshot.tags,
        git_status=G2AdjointGitStatusSnapshot.from_entries((*staged_entries, marker_entry)),
        source_closure=retained_snapshot.source_closure,
    )
    assembly = runner._ReportAssembly(
        config=config,
        marker=marker,
        preflight=retained_snapshot,
        prepublication=retained_snapshot,
        final_snapshot=final_snapshot,
        authorization_preflight=authorization.observation,
        authorization_prepublication=authorization.observation,
        staging=checkpoint.name,
        archives=archives,
        gate8a_dependency=gate8a_dependency,
        evidence=computation.evidence,
        trajectory_digests=runner.g2_adjoint_trajectory_digests(graph),
        wall_times=computation.wall_times,
        artifacts=runner.build_g2_adjoint_support_artifacts(checkpoint, marker_path),
        process=process,
    )
    report = runner.build_g2_adjoint_report(assembly)
    runner.write_g2_adjoint_report(checkpoint, report)
    return _RetainedReplayCheckpoint(
        checkpoint=checkpoint,
        marker_path=marker_path,
        authorization_repository=authorization_repository,
        authorization=authorization,
        final_literal_authority=final_literal_authority,
        graph=graph,
        report=report,
    )


@pytest.fixture(scope="module")
def retained_replay_checkpoint(
    tmp_path_factory: pytest.TempPathFactory,
) -> _RetainedReplayCheckpoint:
    temporary = tmp_path_factory.mktemp("g2-adjoint-retained-replay")
    config = runner.frozen_g2_adjoint_config()
    graph = runner.build_g2_adjoint_numerical_graph(config)
    computation = runner.build_g2_adjoint_scientific_computation(graph)
    return _retained_checkpoint_from_graph(temporary, config, graph, computation)


@pytest.fixture(scope="module")
def published_replay_checkpoint(
    tmp_path_factory: pytest.TempPathFactory,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> _PublishedReplayCheckpoint:
    retained = retained_replay_checkpoint
    repository = tmp_path_factory.mktemp("g2-adjoint-published-replay") / "repository"
    shutil.copytree(retained.authorization_repository, repository, copy_function=os.link)
    shutil.rmtree(repository / retained.checkpoint.name)
    (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).unlink()
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    marker_path = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    historical_staging = repository / (f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}published-replay")
    original_root = runner.PROJECT_ROOT
    original_cwd = Path.cwd()
    patcher = pytest.MonkeyPatch()
    runner.PROJECT_ROOT = repository
    patcher.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained.final_literal_authority,
    )
    os.chdir(repository)
    try:
        marker = runner.create_g2_adjoint_attempt_marker(
            marker_path,
            datetime(2026, 9, 4, tzinfo=UTC),
            _process(repository),
        )
        authorization = runner.observe_g2_adjoint_external_authorization(
            runner._G2AdjointAuthorizationObservationRequest(
                repository_root=repository,
                owned_paths=(G2_ADJOINT_ATTEMPT_MARKER_PATH,),
            )
        )
        source_paths = tuple(item.path for item in authorization.raw_tag.manifest.source_closure)
        preflight = runner.capture_g2_adjoint_source_snapshot(source_paths)
        historical_staging.mkdir()
        for name in (
            G2_ADJOINT_CONFIG_FILENAME,
            G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            G2_ADJOINT_LEDGER_FILENAME,
            G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        ):
            os.link(retained.checkpoint / name, historical_staging / name)
        final_snapshot = runner.capture_g2_adjoint_source_snapshot(source_paths)
        authorization = runner.observe_g2_adjoint_external_authorization(
            runner._G2AdjointAuthorizationObservationRequest(
                repository_root=repository,
                owned_paths=(
                    G2_ADJOINT_ATTEMPT_MARKER_PATH,
                    historical_staging.name,
                    G2_ADJOINT_CHECKPOINT_DIRECTORY,
                ),
            )
        )
        gate8a_dependency, _ = runner.load_and_verify_gate8a_fixture_dependency(repository)
        assembly = runner._ReportAssembly(
            config=retained.report.payload.config,
            marker=marker,
            preflight=preflight,
            prepublication=preflight,
            final_snapshot=final_snapshot,
            authorization_preflight=authorization.observation,
            authorization_prepublication=authorization.observation,
            staging=historical_staging.name,
            archives=retained.report.payload.archives,
            gate8a_dependency=gate8a_dependency,
            evidence=retained.report.payload.evidence,
            trajectory_digests=retained.report.payload.trajectory_digests,
            wall_times=retained.report.payload.provenance.schedule_wall_times,
            artifacts=runner.build_g2_adjoint_support_artifacts(
                historical_staging,
                marker_path,
            ),
            process=_process(repository),
        )
        report = runner.build_g2_adjoint_report(assembly)
        runner.write_g2_adjoint_report(historical_staging, report)
        report_path = historical_staging / G2_ADJOINT_REPORT_FILENAME
        strict_report = G2AdjointReport.model_validate_json(
            report_path.read_bytes(),
            strict=True,
        )
        assert strict_report == report

        def authorize_publication(
            request: runner._G2AdjointProductionObservationRequest,
        ) -> G2AdjointAuthorizationEvidence:
            return runner.observe_g2_adjoint_external_authorization(
                runner._G2AdjointAuthorizationObservationRequest(
                    repository_root=request.repository_root,
                    owned_paths=request.owned_paths,
                )
            )

        patcher.setattr(
            runner,
            "require_g2_adjoint_production_authorization",
            authorize_publication,
        )
        runner._publish_g2_adjoint_checkpoint(
            runner._G2AdjointPublicationRequest(
                staging_directory=historical_staging,
                output_directory=Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
                report=report,
                marker_path=marker_path,
                report_sha256=sha256(report_path.read_bytes()).hexdigest(),
                authorization=authorization,
            )
        )
        assert checkpoint.is_dir()
        assert not historical_staging.exists()
        assert not historical_staging.is_symlink()
        replayed = runner.replay_g2_adjoint_report(checkpoint, marker_path)
    finally:
        patcher.undo()
        runner.PROJECT_ROOT = original_root
        os.chdir(original_cwd)
    return _PublishedReplayCheckpoint(
        checkpoint=checkpoint,
        marker_path=marker_path,
        repository=repository,
        historical_staging=historical_staging,
        report=report,
        replayed=replayed,
    )


@pytest.fixture(scope="module")
def authorization_evidence(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> G2AdjointAuthorizationEvidence:
    return retained_replay_checkpoint.authorization


@pytest.fixture(autouse=True)
def restore_live_final_literal_authority(request: pytest.FixtureRequest) -> Generator[None]:
    authority = runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    if "retained_replay_checkpoint" in request.fixturenames:
        retained = cast(
            _RetainedReplayCheckpoint,
            request.getfixturevalue("retained_replay_checkpoint"),
        )
        runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY = retained.final_literal_authority
    try:
        yield
    finally:
        runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY = authority


@pytest.fixture
def retained_replay_authority(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        runner,
        "PROJECT_ROOT",
        retained_replay_checkpoint.authorization_repository,
    )
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained_replay_checkpoint.final_literal_authority,
    )
    monkeypatch.chdir(retained_replay_checkpoint.authorization_repository)


@pytest.fixture
def copied_replay_authority(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    shutil.copytree(
        retained_replay_checkpoint.authorization_repository,
        tmp_path,
        dirs_exist_ok=True,
    )
    shutil.rmtree(tmp_path / retained_replay_checkpoint.checkpoint.name)
    monkeypatch.setattr(runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained_replay_checkpoint.final_literal_authority,
    )
    monkeypatch.chdir(tmp_path)


def test_phase_safe_authorization_helper_uses_compiled_f2_without_model_construct(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    payload = b'{"simulated":"candidate"}\n'
    amendment = b"frozen envelope\n```json\n" + payload + b"```\n"
    amendment_path = tmp_path / AUTHORIZATION_FINAL_LITERALS_PATH
    amendment_path.parent.mkdir(parents=True)
    amendment_path.write_bytes(amendment)
    with monkeypatch.context() as pending:
        pending.setattr(adjoint_models, "G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256", None)
        pending.setattr(adjoint_models, "G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256", None)
        pending.setattr(adjoint_models, "G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH", None)
        authority = G2AdjointFinalLiteralAuthority(
            path=AUTHORIZATION_FINAL_LITERALS_PATH,
            amendment_sha256=sha256(amendment).hexdigest(),
            payload_sha256=sha256(payload).hexdigest(),
            payload_length=len(payload),
        )
    monkeypatch.setattr(
        adjoint_models,
        "G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256",
        authority.amendment_sha256,
    )
    monkeypatch.setattr(
        adjoint_models,
        "G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256",
        authority.payload_sha256,
    )
    monkeypatch.setattr(
        adjoint_models,
        "G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH",
        authority.payload_length,
    )
    monkeypatch.setattr(runner, "G2_ADJOINT_FINAL_LITERAL_AUTHORITY", authority)
    monkeypatch.setattr(runner, "PROJECT_ROOT", tmp_path)
    projected = Mock(spec=G2AdjointFinalLiteralCandidate)
    projected.canonical_json_line.return_value = payload
    strict = Mock(spec=G2AdjointFinalLiteralCandidate)
    strict.canonical_json_line.return_value = payload
    loader = Mock(return_value=strict)
    monkeypatch.setattr(runner, "load_g2_adjoint_final_literals", loader)

    observed_amendment, observed_authority = _phase_safe_final_literals(
        cast(G2AdjointFinalLiteralCandidate, projected)
    )

    assert observed_amendment == amendment
    assert observed_authority == authority
    loader.assert_called_once_with(tmp_path)
    projected.canonical_json_line.assert_called_once_with()
    strict.canonical_json_line.assert_called_once_with()


def test_real_publication_then_canonical_public_replay_succeeds(
    published_replay_checkpoint: _PublishedReplayCheckpoint,
) -> None:
    published = published_replay_checkpoint

    assert published.replayed == published.report
    assert published.checkpoint.is_dir()
    assert published.marker_path.is_file()
    assert not published.historical_staging.exists()
    assert not published.historical_staging.is_symlink()


@pytest.mark.parametrize(
    "historical_stage_kind",
    ("empty_directory", "regular_file", "dangling_symlink"),
)
def test_canonical_public_replay_rejects_recreated_historical_staging_before_reconstruction(
    historical_stage_kind: Literal["empty_directory", "regular_file", "dangling_symlink"],
    published_replay_checkpoint: _PublishedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    published = published_replay_checkpoint
    historical_staging = published.historical_staging
    if historical_stage_kind == "empty_directory":
        historical_staging.mkdir()
    elif historical_stage_kind == "regular_file":
        historical_staging.write_bytes(b"hostile historical stage\n")
    else:
        historical_staging.symlink_to(published.repository / "absent-symlink-target")
    monkeypatch.setattr(runner, "PROJECT_ROOT", published.repository)
    monkeypatch.chdir(published.repository)
    monkeypatch.setattr(
        runner,
        "capture_g2_adjoint_source_snapshot",
        Mock(side_effect=AssertionError("support hashing reached after historical-stage drift")),
    )
    monkeypatch.setattr(
        runner,
        "_require_g2_adjoint_support_artifact",
        Mock(side_effect=AssertionError("support hashing reached after historical-stage drift")),
    )
    monkeypatch.setattr(
        runner,
        "read_and_verify_g2_adjoint_archive",
        Mock(side_effect=AssertionError("archive replay reached after historical-stage drift")),
    )
    monkeypatch.setattr(
        runner,
        "build_g2_adjoint_numerical_graph",
        Mock(side_effect=AssertionError("numerics reached after historical-stage drift")),
    )
    try:
        with pytest.raises(RuntimeError, match="historical staging path exists"):
            runner.replay_g2_adjoint_report(
                published.checkpoint,
                published.marker_path,
            )
    finally:
        if historical_staging.is_symlink() or historical_staging.is_file():
            historical_staging.unlink()
        else:
            historical_staging.rmdir()


def test_canonical_public_replay_rejects_extra_checkpoint_entry_before_support_or_science(
    published_replay_checkpoint: _PublishedReplayCheckpoint,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    published = published_replay_checkpoint
    extra = published.checkpoint / "hostile-extra"
    extra.write_bytes(b"hostile\n")
    support = Mock(side_effect=AssertionError("support hashing reached after entry drift"))
    science = Mock(side_effect=AssertionError("science reached after entry drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", published.repository)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained_replay_checkpoint.final_literal_authority,
    )
    monkeypatch.chdir(published.repository)
    monkeypatch.setattr(runner, "_require_g2_adjoint_support_artifact", support)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", science)
    try:
        with pytest.raises(RuntimeError, match="canonical checkpoint entries drifted"):
            runner.replay_g2_adjoint_report(published.checkpoint, published.marker_path)
    finally:
        extra.unlink()

    support.assert_not_called()
    science.assert_not_called()


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "foreign_prefix",
        "empty_suffix",
        "nested",
        "absolute",
        "missing_entry",
        "extra_entry",
        "wrong_filename",
        "wrong_status",
        "rename_source",
        "preflight_extra",
        "prepublication_extra",
        "final_extra_output",
        "final_extra_marker_prefix",
    ),
)
def test_provenance_rejects_every_historical_staging_identity_and_status_mutation(
    mutation_kind: _StagingProvenanceMutation,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    document = retained_replay_checkpoint.report.payload.provenance.model_dump(mode="python")
    staging = retained_replay_checkpoint.report.payload.provenance.staging_artifact_directory
    if mutation_kind in ("foreign_prefix", "empty_suffix", "nested", "absolute"):
        document["staging_artifact_directory"] = {
            "foreign_prefix": ".foreign-stage-hostile",
            "empty_suffix": G2_ADJOINT_STAGING_DIRECTORY_PREFIX,
            "nested": f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}hostile/nested",
            "absolute": f"/{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}hostile",
        }[mutation_kind]
    else:
        snapshot_name = {
            "preflight_extra": "preflight_snapshot",
            "prepublication_extra": "prepublication_snapshot",
        }.get(mutation_kind, "final_snapshot")
        snapshot = cast(dict[str, object], document[snapshot_name])
        status = cast(dict[str, object], snapshot["git_status"])
        entries = list(cast(tuple[dict[str, object], ...], status["entries"]))
        status["entries"] = entries
        if mutation_kind in {
            "preflight_extra",
            "prepublication_extra",
            "final_extra_output",
            "final_extra_marker_prefix",
        }:
            hostile_path = {
                "preflight_extra": f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/hostile",
                "prepublication_extra": f"{G2_ADJOINT_ATTEMPT_MARKER_PATH}.hostile",
                "final_extra_output": f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/hostile",
                "final_extra_marker_prefix": f"{G2_ADJOINT_ATTEMPT_MARKER_PATH}.hostile",
            }[mutation_kind]
            entries.append(
                {
                    "index_status": "?",
                    "worktree_status": "?",
                    "path": hostile_path,
                    "source_path": None,
                }
            )
            with pytest.raises(ValidationError):
                G2AdjointProvenance.model_validate(document, strict=True)
            return
        staged_indices = [
            index
            for index, entry in enumerate(entries)
            if cast(str, entry["path"]).startswith(f"{staging}/")
        ]
        assert len(staged_indices) == 4
        first = staged_indices[0]
        if mutation_kind == "missing_entry":
            entries.pop(first)
        elif mutation_kind == "extra_entry":
            entries.insert(
                first,
                {
                    "index_status": "?",
                    "worktree_status": "?",
                    "path": f"{staging}/extra",
                    "source_path": None,
                },
            )
        elif mutation_kind == "wrong_filename":
            entries[first]["path"] = f"{staging}/wrong-config.json"
        elif mutation_kind == "wrong_status":
            entries[first]["index_status"] = "M"
        else:
            entries[first]["source_path"] = f"{staging}/source"

    with pytest.raises(ValidationError):
        G2AdjointProvenance.model_validate(document, strict=True)


def test_live_staging_replay_cannot_use_recorded_only_historical_normalization(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    provenance = retained_replay_checkpoint.report.payload.provenance
    snapshot = provenance.final_snapshot
    marker = G2_ADJOINT_ATTEMPT_MARKER_PATH
    staging = provenance.staging_artifact_directory

    assert runner.require_unchanged_g2_adjoint_source_state(
        snapshot,
        snapshot,
        (marker, staging),
        (marker, staging),
    )
    with pytest.raises(RuntimeError, match="source checkout changed"):
        runner.require_unchanged_g2_adjoint_source_state(
            snapshot,
            snapshot,
            (marker, staging),
            (marker, G2_ADJOINT_CHECKPOINT_DIRECTORY),
        )


def test_public_replay_api_rejects_caller_supplied_historical_exclusion(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint

    with pytest.raises(TypeError):
        runner.replay_g2_adjoint_report(
            retained.checkpoint,
            retained.marker_path,
            (retained.checkpoint.name,),  # type: ignore[call-arg]
        )


def test_frozen_config_has_exact_schedule_geometry_and_gate8a_locks() -> None:
    config = runner.frozen_g2_adjoint_config()

    assert (
        tuple((item.run_id, item.time_step, item.step_count) for item in config.integrations)
        == G2_ADJOINT_SCHEDULES
    )
    assert config.h1_length_scales == G2_ADJOINT_H1_LENGTHS
    assert config.finite_difference_epsilons == G2_ADJOINT_EPSILONS
    assert config.primary_epsilon == G2_ADJOINT_PRIMARY_EPSILON
    assert config.retained_gate8a_fixture_archive_sha256 == (
        "0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb"
    )
    assert sum(10 * integration.step_count + 53 for integration in config.integrations) + 7 == 2966
    assert 52 * len(config.integrations) == 156


def test_candidate_authorization_closure_is_complete_sorted_and_categorized() -> None:
    paths = AUTHORIZATION_CANDIDATE_SOURCE_CLOSURE_PATHS

    assert len(paths) == 77
    assert paths == tuple(sorted(set(paths)))
    assert sum(path.startswith("private-plans/") for path in paths) == 14
    assert sum(path.startswith("research/runs/") for path in paths) == 20
    assert sum(path.startswith("src/ns_persistence/") for path in paths) == 20
    assert sum(path.startswith("tests/") for path in paths) == 11
    for path in paths:
        source = runner.PROJECT_ROOT.joinpath(*Path(path).parts)
        if path == AUTHORIZATION_FINAL_LITERALS_PATH:
            if source.exists() or source.is_symlink():
                assert source.is_file()
                assert not source.is_symlink()
            continue
        assert source.is_file()
        assert not source.is_symlink()
    assert {
        "README.md",
        "pyproject.toml",
        "research/g2-gate8a-v3-production.md",
        "research/g2-primary-source-audit.md",
        "sources/README.md",
        "uv.lock",
    }.issubset(paths)


def test_v2_final_literal_authority_phase_is_internally_consistent() -> None:
    authority = runner.G2_ADJOINT_FINAL_LITERAL_AUTHORITY
    final_literals = runner.PROJECT_ROOT / AUTHORIZATION_FINAL_LITERALS_PATH
    if authority is None:
        if final_literals.exists() or final_literals.is_symlink():
            assert final_literals.is_file()
            assert not final_literals.is_symlink()
            with pytest.raises(RuntimeError, match="authority is not compiled"):
                runner.load_g2_adjoint_final_literals(runner.PROJECT_ROOT)
        else:
            with pytest.raises(RuntimeError, match="authority is not compiled"):
                runner.load_g2_adjoint_final_literals(runner.PROJECT_ROOT)
        return
    assert final_literals.is_file()
    assert not final_literals.is_symlink()
    candidate = runner.load_g2_adjoint_final_literals(runner.PROJECT_ROOT)
    assert (
        candidate.canonical_json_line()
        == runner._strict_final_literals_from_amendment_bytes(
            final_literals.read_bytes()
        ).canonical_json_line()
    )


@pytest.mark.parametrize("lock_index", tuple(range(10)))
@pytest.mark.parametrize("mutation_kind", ("bytes", "missing", "symlink"))
def test_final_literal_builder_rejects_every_preregistration_file_mutation_before_science(
    lock_index: int,
    mutation_kind: Literal["bytes", "missing", "symlink"],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    for path, _ in G2_ADJOINT_PREREGISTRATION_LOCKS:
        destination = repository.joinpath(*Path(path).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        os.link(runner.PROJECT_ROOT.joinpath(*Path(path).parts), destination)
    mutated_path = repository.joinpath(*Path(G2_ADJOINT_PREREGISTRATION_LOCKS[lock_index][0]).parts)
    mutated_path.unlink()
    if mutation_kind == "bytes":
        mutated_path.write_bytes(b"hostile preregistration bytes\n")
    elif mutation_kind == "symlink":
        mutated_path.symlink_to(runner.PROJECT_ROOT / G2_ADJOINT_PREREGISTRATION_LOCKS[0][0])
    science = Mock(side_effect=AssertionError("science reached after preregistration drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", science)

    with pytest.raises(RuntimeError, match="preregistration file lock drifted"):
        runner.build_g2_adjoint_final_literal_candidate()

    science.assert_not_called()


def test_final_literal_builder_rejects_preregistration_order_drift_before_science(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    science = Mock(side_effect=AssertionError("science reached after preregistration order drift"))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_PREREGISTRATION_LOCKS",
        tuple(reversed(G2_ADJOINT_PREREGISTRATION_LOCKS)),
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", science)

    with pytest.raises(RuntimeError, match="preregistration lock path order drifted"):
        runner.build_g2_adjoint_final_literal_candidate()

    science.assert_not_called()


def test_v2_source_closure_is_exact_sorted_union_of_v1_and_nine_additions() -> None:
    v1_paths = runner.load_g2_adjoint_v1_final_literals(runner.PROJECT_ROOT).source_closure_paths
    additions = (
        AUTHORIZATION_FINAL_LITERALS_PATH,
        "private-plans/g2-adjoint-manifold-v2-gate.md",
        "research/g2-gate8b-v1-production-invalid.md",
        "research/runs/g2-adjoint-manifold-v1-attempt.json",
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-config.json",
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-fixtures.npz",
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-ledger.md",
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-report.json",
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-results.npz",
    )
    expected = tuple(sorted(set((*v1_paths, *additions)), key=lambda path: path.encode("utf-8")))

    assert len(v1_paths) == len(set(v1_paths)) == 68
    assert v1_paths == tuple(sorted(v1_paths, key=lambda path: path.encode("utf-8")))
    assert len(additions) == len(set(additions)) == 9
    assert len(expected) == len(set(expected)) == 77
    assert expected == G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS
    assert runner.require_g2_adjoint_v2_source_closure_construction(runner.PROJECT_ROOT)


def test_final_literal_builder_rejects_compiled_closure_order_drift_before_science(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    science = Mock(side_effect=AssertionError("science reached after closure construction drift"))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS",
        tuple(reversed(G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS)),
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", science)

    with pytest.raises(RuntimeError, match="source closure construction drifted"):
        runner.build_g2_adjoint_final_literal_candidate()

    science.assert_not_called()


@pytest.mark.parametrize(
    ("mutation_kind", "expected_error"),
    (
        ("missing_fence", "fence drifted"),
        ("duplicate_fence", "fence drifted"),
        ("payload", "payload identity drifted"),
    ),
)
def test_final_literal_amendment_parser_rejects_every_identity_mutation(
    mutation_kind: Literal["missing_fence", "duplicate_fence", "payload"],
    expected_error: str,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    amendment = (
        retained_replay_checkpoint.authorization_repository / AUTHORIZATION_FINAL_LITERALS_PATH
    ).read_bytes()
    if mutation_kind == "missing_fence":
        mutated = amendment.replace(runner.FINAL_LITERALS_JSON_FENCE_OPEN, b"```JSON\n", 1)
    elif mutation_kind == "duplicate_fence":
        mutated = amendment.replace(
            runner.FINAL_LITERALS_JSON_FENCE_CLOSE,
            runner.FINAL_LITERALS_JSON_FENCE_CLOSE * 2,
            1,
        )
    else:
        payload_start = amendment.index(runner.FINAL_LITERALS_JSON_FENCE_OPEN) + len(
            runner.FINAL_LITERALS_JSON_FENCE_OPEN
        )
        mutated = amendment[:payload_start] + b"[" + amendment[payload_start + 1 :]

    with pytest.raises(RuntimeError, match=expected_error):
        runner._strict_final_literals_from_amendment_bytes(mutated)


def test_final_literal_loader_rejects_whole_amendment_drift(
    tmp_path: Path,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    amendment_path = tmp_path / AUTHORIZATION_FINAL_LITERALS_PATH
    amendment_path.parent.mkdir(parents=True)
    amendment_path.write_bytes(
        (
            retained_replay_checkpoint.authorization_repository / AUTHORIZATION_FINAL_LITERALS_PATH
        ).read_bytes()
        + b"hostile"
    )

    with pytest.raises(RuntimeError, match="amendment digest drifted"):
        runner.load_g2_adjoint_final_literals(tmp_path)


@pytest.mark.parametrize(
    ("mutation_kind", "expected_error"),
    (
        ("duplicate", "duplicate JSON key"),
        ("nan", "nonfinite JSON constant"),
        ("positive_infinity", "nonfinite JSON constant"),
        ("negative_infinity", "nonfinite JSON constant"),
    ),
)
def test_final_literal_candidate_parser_rejects_duplicate_keys_and_nonfinite_constants(
    mutation_kind: Literal["duplicate", "nan", "positive_infinity", "negative_infinity"],
    expected_error: str,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    amendment = (
        retained_replay_checkpoint.authorization_repository / AUTHORIZATION_FINAL_LITERALS_PATH
    ).read_bytes()
    _, payload_and_suffix = amendment.split(runner.FINAL_LITERALS_JSON_FENCE_OPEN, maxsplit=1)
    payload, _ = payload_and_suffix.split(runner.FINAL_LITERALS_JSON_FENCE_CLOSE, maxsplit=1)
    schema_field = b'"schema_version":"g2-adjoint-manifold-final-literals-candidate-v2",'
    if mutation_kind == "duplicate":
        mutated = payload.replace(b"{" + schema_field, b"{" + schema_field + schema_field, 1)
    else:
        constant = {
            "nan": b"NaN",
            "positive_infinity": b"Infinity",
            "negative_infinity": b"-Infinity",
        }[mutation_kind]
        mutated = payload.replace(b'"viscosity":0.01', b'"viscosity":' + constant, 1)

    with pytest.raises(ValueError, match=expected_error):
        G2AdjointFinalLiteralCandidate.from_canonical_json_line(mutated)


def test_final_literal_loader_rejects_signed_zero_current_config_drift(
    monkeypatch: pytest.MonkeyPatch,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    current = runner.frozen_g2_adjoint_config()
    document = current.model_dump(mode="python")
    length_scales = cast(tuple[float, float], document["h1_length_scales"])
    assert length_scales[0] == 0.0
    document["h1_length_scales"] = (-0.0, length_scales[1])
    signed_zero_config = G2AdjointConfig.model_validate(document, strict=True)
    assert signed_zero_config == current
    assert signed_zero_config.model_dump_json() != current.model_dump_json()
    monkeypatch.setattr(runner, "frozen_g2_adjoint_config", lambda: signed_zero_config)

    with pytest.raises(RuntimeError, match="source lock drifted"):
        runner.load_g2_adjoint_final_literals(retained_replay_checkpoint.authorization_repository)


def test_final_literal_candidate_is_strict_canonical_and_precommit_only(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    candidate = runner.project_g2_adjoint_final_literal_candidate(
        retained.report.payload.config,
        retained.graph,
        retained.report.payload.evidence,
    )
    payload = candidate.canonical_json_line()
    parsed = G2AdjointFinalLiteralCandidate.from_canonical_json_line(payload)
    final_literals = runner.load_g2_adjoint_final_literals(retained.authorization_repository)

    assert parsed == candidate
    assert parsed == final_literals
    assert payload == final_literals.canonical_json_line()
    assert payload.endswith(b"\n")
    assert not payload.endswith(b"\n\n")
    assert b"\r" not in payload
    assert candidate.source_closure_paths == G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS
    assert len(candidate.source_closure_paths) == 77
    assert tuple(item.path for item in candidate.effective_plan_prefix_locks) == tuple(
        path for path, _ in G2_ADJOINT_PREREGISTRATION_LOCKS
    )
    assert candidate.final_literals_amendment_path == AUTHORIZATION_FINAL_LITERALS_PATH
    assert candidate.production_command.operator_launcher == G2_ADJOINT_PRODUCTION_COMMAND
    assert candidate.production_command.python_executable == G2_ADJOINT_PYTHON_EXECUTABLE
    assert candidate.serialization_literals.archive_shape == (3, 32, 32, 32)
    document = json.loads(payload)
    for forbidden_key in (
        "final_literals_amendment_sha256",
        "target_commit",
        "source_closure",
        "source_closure_sha256",
        "commit_epoch",
        "manifest_sha256",
        "raw_tag_bytes",
        "tag_object_id",
        "wall_time",
        "margin",
        "verdict",
        "status",
        "started_at",
        "staging",
        "authorization_preflight",
    ):
        assert forbidden_key not in document


def test_manifest_constructor_adds_only_postcommit_authority(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint.authorization
    final_literals = runner.load_g2_adjoint_final_literals(
        retained_replay_checkpoint.authorization_repository
    )

    reconstructed = G2AdjointAuthorizationManifest.from_final_literals(
        retained.observation.target_commit,
        retained.raw_tag.manifest.source_closure,
        final_literals,
        retained.raw_tag.manifest.final_literals_amendment_sha256,
    )

    assert reconstructed == retained.raw_tag.manifest
    assert reconstructed.final_literal_graph() == final_literals.literal_graph
    assert reconstructed.production_command == final_literals.production_command
    assert reconstructed.runtime_locks == final_literals.runtime_locks
    assert reconstructed.git_preconditions == final_literals.git_preconditions
    assert reconstructed.artifact_graph == final_literals.artifact_graph


@pytest.mark.parametrize(
    "field_family",
    (
        "production_command",
        "runtime",
        "git_precondition",
        "artifact_path",
        "artifact_role",
        "availability",
        "fixture_member",
        "result_member",
        "structure_mapping",
        "ledger_row",
        "ledger_count",
        "run_row",
        "scope",
    ),
)
def test_manifest_final_literal_gate_rejects_every_shared_field_family_mutation(
    field_family: _FinalLiteralManifestFieldFamily,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    manifest = retained.authorization.raw_tag.manifest
    update: dict[str, object]
    if field_family == "production_command":
        update = {
            "production_command": manifest.production_command.model_copy(
                update={"working_directory": "/tmp/hostile-working-directory"}
            )
        }
    elif field_family == "runtime":
        update = {
            "runtime_locks": manifest.runtime_locks.model_copy(
                update={"platform_identifier": "hostile-platform"}
            )
        }
    elif field_family == "git_precondition":
        update = {
            "git_preconditions": manifest.git_preconditions.model_copy(
                update={"tags_pointing_at_target": ()}
            )
        }
    elif field_family == "artifact_path":
        update = {
            "artifact_graph": manifest.artifact_graph.model_copy(
                update={"root_staging_prefix": ".hostile-stage-"}
            )
        }
    elif field_family == "artifact_role":
        roles = manifest.artifact_graph.support_role_order
        update = {
            "artifact_graph": manifest.artifact_graph.model_copy(
                update={"support_role_order": (roles[1], roles[0], *roles[2:])}
            )
        }
    elif field_family == "availability":
        first_availability = manifest.availability_records[0]
        update = {
            "availability_records": (
                first_availability.model_copy(
                    update={
                        "projected_tangent_enstrophy": (
                            first_availability.projected_tangent_enstrophy + 1.0
                        )
                    }
                ),
                *manifest.availability_records[1:],
            )
        }
    elif field_family == "fixture_member":
        update = {
            "fixture_archive_members": (
                manifest.fixture_archive_members[1],
                manifest.fixture_archive_members[0],
                *manifest.fixture_archive_members[2:],
            )
        }
    elif field_family == "result_member":
        update = {
            "result_archive_members": (
                manifest.result_archive_members[1],
                manifest.result_archive_members[0],
                *manifest.result_archive_members[2:],
            )
        }
    elif field_family == "structure_mapping":
        update = {
            "structure_records": (
                manifest.structure_records[1],
                manifest.structure_records[0],
                *manifest.structure_records[2:],
            )
        }
    elif field_family == "ledger_row":
        update = {
            "ledger_row_ids": (
                manifest.ledger_row_ids[1],
                manifest.ledger_row_ids[0],
                *manifest.ledger_row_ids[2:],
            )
        }
    elif field_family == "ledger_count":
        update = {"ledger_row_count": manifest.ledger_row_count + 1}
    elif field_family == "run_row":
        update = {
            "run_row_ids": (
                manifest.run_row_ids[1],
                manifest.run_row_ids[0],
                manifest.run_row_ids[2],
            )
        }
    else:
        update = {
            "scientific_scope": manifest.scientific_scope.model_copy(
                update={"optimizer_certified": True}
            )
        }
    hostile = manifest.model_copy(update=update)
    hostile_json = hostile.canonical_json_bytes()
    strictly_valid_family = field_family in ("runtime", "availability", "ledger_row")
    if strictly_valid_family:
        strictly_valid = G2AdjointAuthorizationManifest.model_validate_json(
            hostile_json,
            strict=True,
        )
        assert strictly_valid.canonical_json_bytes() == hostile_json
    else:
        with pytest.raises(ValidationError):
            G2AdjointAuthorizationManifest.model_validate_json(hostile_json, strict=True)

    repository = tmp_path / f"{field_family}-authorization-repository"
    shutil.copytree(retained.authorization_repository, repository, copy_function=os.link)
    shutil.rmtree(repository / retained.checkpoint.name)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    marker.unlink()
    assert not checkpoint.exists()
    canonical_id = retained.authorization.observation.tag_object_id
    hostile_raw_tag = hostile.raw_tag_bytes(AUTHORIZATION_COMMIT_EPOCH)
    hostile_id = _write_raw_tag_object(repository, hostile_raw_tag)
    runtime_guard = Mock(side_effect=AssertionError("runtime reached after manifest drift"))
    staging_builder = Mock(side_effect=AssertionError("staging reached after manifest drift"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached after manifest drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.chdir(repository)

    try:
        _set_authorization_ref(repository, hostile_id)
        with pytest.raises(RuntimeError) as rejection:
            runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))
    finally:
        _set_authorization_ref(repository, canonical_id)

    if strictly_valid_family:
        assert str(rejection.value) == "Gate 8B authorization manifest differs from final literals"
    else:
        assert str(rejection.value) == "Gate 8B authorization manifest is not strict JSON"
        assert isinstance(rejection.value.__cause__, ValidationError)
    assert marker.is_file()
    assert not marker.is_symlink()
    assert not checkpoint.exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )
    runtime_guard.assert_not_called()
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()


def test_manifest_rejects_coordinated_final_literal_digest_drift(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    document = retained_replay_checkpoint.authorization.raw_tag.manifest.model_dump(mode="python")
    hostile_digest = "0" * 64
    document["final_literals_amendment_sha256"] = hostile_digest
    plan_locks = cast(tuple[dict[str, object], ...], document["effective_plan_locks"])
    plan_locks[-1]["sha256"] = hostile_digest
    source_closure_document = cast(tuple[dict[str, object], ...], document["source_closure"])
    final_source = next(
        item
        for item in source_closure_document
        if item["path"] == AUTHORIZATION_FINAL_LITERALS_PATH
    )
    final_source["sha256"] = hostile_digest
    source_closure = tuple(
        G2AdjointAuthorizationSourceFile.model_validate(item, strict=True)
        for item in source_closure_document
    )
    document["source_closure_sha256"] = sha256(
        G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER.dump_json(source_closure)
    ).hexdigest()

    manifest = G2AdjointAuthorizationManifest.model_validate(document, strict=True)
    final_literals = runner.load_g2_adjoint_final_literals(
        retained_replay_checkpoint.authorization_repository
    )

    with pytest.raises(RuntimeError, match="manifest differs from final literals"):
        runner.require_g2_adjoint_manifest_matches_final_literals(manifest, final_literals)


def test_final_literal_projector_cannot_reach_forbidden_side_effect_boundaries(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    retained = retained_replay_checkpoint
    forbidden = Mock(side_effect=AssertionError("final-literal projector reached side effect"))
    for name in (
        "create_g2_adjoint_attempt_marker",
        "create_g2_adjoint_staging_directory",
        "write_canonical_g2_adjoint_archive",
        "_write_array_member",
        "_write_text_file",
        "write_g2_adjoint_metadata",
        "write_g2_adjoint_report",
        "seal_and_publish_g2_adjoint_checkpoint",
        "_publish_g2_adjoint_checkpoint",
        "_raw_git",
        "_run_raw_git",
        "run_g2_adjoint_manifold",
    ):
        monkeypatch.setattr(runner, name, forbidden)
    canonical_paths = (
        runner.PROJECT_ROOT / G2_ADJOINT_ATTEMPT_MARKER_PATH,
        runner.PROJECT_ROOT / G2_ADJOINT_CHECKPOINT_DIRECTORY,
        Path(G2_ADJOINT_PYCACHE_PREFIX),
    )
    before = tuple(path.exists() or path.is_symlink() for path in canonical_paths)

    candidate = runner.project_g2_adjoint_final_literal_candidate(
        retained.report.payload.config,
        retained.graph,
        retained.report.payload.evidence,
    )

    assert candidate.literal_graph.ledger_row_count == len(candidate.literal_graph.ledger_row_ids)
    assert tuple(path.exists() or path.is_symlink() for path in canonical_paths) == before
    forbidden.assert_not_called()


def test_mocked_final_literal_build_render_and_cli_bridge_is_side_effect_free(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
) -> None:
    retained = retained_replay_checkpoint
    computation = runner.G2AdjointScientificComputation(
        evidence=retained.report.payload.evidence,
        wall_times=retained.report.payload.provenance.schedule_wall_times,
    )
    graph_builder = Mock(return_value=retained.graph)
    science_builder = Mock(return_value=computation)
    forbidden = Mock(side_effect=AssertionError("final-literal bridge reached side effect"))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", graph_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_scientific_computation", science_builder)
    for name in (
        "create_g2_adjoint_attempt_marker",
        "create_g2_adjoint_staging_directory",
        "write_canonical_g2_adjoint_archive",
        "_write_array_member",
        "_write_text_file",
        "write_g2_adjoint_metadata",
        "write_g2_adjoint_report",
        "seal_and_publish_g2_adjoint_checkpoint",
        "_publish_g2_adjoint_checkpoint",
        "_raw_git",
        "_run_raw_git",
        "run_g2_adjoint_manifold",
    ):
        monkeypatch.setattr(runner, name, forbidden)
    repository = Path(G2_ADJOINT_PRODUCTION_ROOT)
    canonical_paths = (
        repository / G2_ADJOINT_ATTEMPT_MARKER_PATH,
        repository / G2_ADJOINT_CHECKPOINT_DIRECTORY,
        Path(G2_ADJOINT_PYCACHE_PREFIX),
    )
    staging_before = tuple(
        item.name
        for item in repository.iterdir()
        if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
    )
    refs_before = subprocess.run(
        ("git", "show-ref"),
        cwd=repository,
        check=False,
        capture_output=True,
    ).stdout
    objects_before = subprocess.run(
        ("git", "count-objects", "-v"),
        cwd=repository,
        check=True,
        capture_output=True,
    ).stdout
    absence_before = tuple(path.exists() or path.is_symlink() for path in canonical_paths)

    candidate = runner.build_g2_adjoint_final_literal_candidate()
    rendered = runner.render_g2_adjoint_final_literals()
    assert rendered == candidate.canonical_json_line()
    assert G2AdjointFinalLiteralCandidate.from_canonical_json_line(rendered) == candidate
    assert capsysbinary.readouterr() == (b"", b"")
    assert runner.main(("--render-final-literals",)) == 0
    captured = capsysbinary.readouterr()

    assert captured.out == rendered
    assert captured.err == b""
    assert tuple(path.exists() or path.is_symlink() for path in canonical_paths) == absence_before
    assert (
        tuple(
            item.name
            for item in repository.iterdir()
            if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
        )
        == staging_before
    )
    assert (
        subprocess.run(
            ("git", "show-ref"),
            cwd=repository,
            check=False,
            capture_output=True,
        ).stdout
        == refs_before
    )
    assert (
        subprocess.run(
            ("git", "count-objects", "-v"),
            cwd=repository,
            check=True,
            capture_output=True,
        ).stdout
        == objects_before
    )
    assert graph_builder.call_count == 3
    assert science_builder.call_count == 3
    forbidden.assert_not_called()


def test_final_literal_cli_routing_is_stdout_only_with_renderer_mocked(
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
) -> None:
    payload = b'{"candidate":"mocked"}\n'
    renderer = Mock(return_value=payload)
    production = Mock(side_effect=AssertionError("production reached from renderer mode"))
    monkeypatch.setattr(runner, "render_g2_adjoint_final_literals", renderer)
    monkeypatch.setattr(runner, "run_g2_adjoint_manifold", production)

    assert runner.main(("--render-final-literals",)) == 0

    captured = capsysbinary.readouterr()
    assert captured.out == payload
    assert captured.err == b""
    renderer.assert_called_once_with()
    production.assert_not_called()


def test_final_literal_cli_rejects_production_mode_combination() -> None:
    with pytest.raises(SystemExit) as rejection:
        runner.parse_g2_adjoint_cli_arguments(
            (
                "--render-final-literals",
                "--output-directory",
                G2_ADJOINT_CHECKPOINT_DIRECTORY,
            )
        )

    assert rejection.value.code == 2


def test_public_replay_cli_routes_only_to_canonical_replay_without_side_effects(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = Path(G2_ADJOINT_CHECKPOINT_DIRECTORY)
    process = _replay_process()
    runtime_guard = Mock(return_value=True)
    invocation_guard = Mock(return_value=True)
    replay = Mock(return_value=retained_replay_checkpoint.report)
    forbidden = Mock(side_effect=AssertionError("non-replay CLI boundary reached"))
    repository = Path(G2_ADJOINT_PRODUCTION_ROOT)
    canonical_paths = (
        repository / G2_ADJOINT_ATTEMPT_MARKER_PATH,
        repository / G2_ADJOINT_CHECKPOINT_DIRECTORY,
        Path(G2_ADJOINT_PYCACHE_PREFIX),
    )
    staging_before = tuple(
        item.name
        for item in repository.iterdir()
        if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
    )
    absence_before = tuple(path.exists() or path.is_symlink() for path in canonical_paths)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", Mock(return_value=process))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_replay_invocation", invocation_guard)
    monkeypatch.setattr(runner, "replay_g2_adjoint_report", replay)
    for name in (
        "render_g2_adjoint_final_literals",
        "render_g2_adjoint_authorization_candidate",
        "run_g2_adjoint_manifold",
        "create_g2_adjoint_attempt_marker",
        "create_g2_adjoint_staging_directory",
        "seal_and_publish_g2_adjoint_checkpoint",
        "_publish_g2_adjoint_checkpoint",
    ):
        monkeypatch.setattr(runner, name, forbidden)

    assert runner.main(("--replay-checkpoint", G2_ADJOINT_CHECKPOINT_DIRECTORY)) == 0

    runtime_guard.assert_called_once_with()
    invocation_guard.assert_called_once_with(checkpoint, process)
    replay.assert_called_once_with(
        checkpoint,
        repository / G2_ADJOINT_ATTEMPT_MARKER_PATH,
    )
    forbidden.assert_not_called()
    assert tuple(path.exists() or path.is_symlink() for path in canonical_paths) == absence_before
    assert (
        tuple(
            item.name
            for item in repository.iterdir()
            if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
        )
        == staging_before
    )


@pytest.mark.parametrize(
    "other_mode",
    ("--output-directory", "--render-final-literals", "--render-authorization-candidate"),
)
def test_public_replay_cli_is_mutually_exclusive_with_every_other_mode(
    other_mode: Literal[
        "--output-directory",
        "--render-final-literals",
        "--render-authorization-candidate",
    ],
) -> None:
    arguments = ["--replay-checkpoint", G2_ADJOINT_CHECKPOINT_DIRECTORY, other_mode]
    if other_mode == "--output-directory":
        arguments.append(G2_ADJOINT_CHECKPOINT_DIRECTORY)

    with pytest.raises(SystemExit) as rejection:
        runner.parse_g2_adjoint_cli_arguments(tuple(arguments))

    assert rejection.value.code == 2


def test_public_replay_invocation_is_distinct_from_production_invocation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Path(G2_ADJOINT_PRODUCTION_ROOT)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    assert runner.require_frozen_g2_adjoint_replay_invocation(
        Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
        _replay_process(),
    )
    with pytest.raises(RuntimeError, match="public replay invocation is not frozen"):
        runner.require_frozen_g2_adjoint_replay_invocation(
            Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            _process(),
        )


def test_authorization_candidate_repository_observation_is_read_only_and_requires_absent_ref(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "authorization-candidate-repository"
    shutil.copytree(retained.authorization_repository, repository)
    (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).unlink()
    shutil.rmtree(repository / retained.checkpoint.name)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "G2_ADJOINT_PRODUCTION_ROOT", repository.as_posix())
    monkeypatch.chdir(repository)

    with pytest.raises(RuntimeError, match="requires the canonical ref absent"):
        runner._observe_g2_adjoint_authorization_candidate_commit()

    _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
    refs_before = _test_git(repository, ("for-each-ref", "--format=%(refname)"))
    objects_before = _test_git(repository, ("count-objects", "-v"))
    status_before = _test_git(repository, ("status", "--porcelain=v1", "-z"))

    observed = runner._observe_g2_adjoint_authorization_candidate_commit()

    assert observed == retained.authorization.observation.target_commit
    assert _test_git(repository, ("for-each-ref", "--format=%(refname)")) == refs_before
    assert _test_git(repository, ("count-objects", "-v")) == objects_before
    assert _test_git(repository, ("status", "--porcelain=v1", "-z")) == status_before == b""


def test_mocked_authorization_candidate_build_render_and_cli_bridge_is_side_effect_free(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    target_commit = retained.authorization.observation.target_commit
    observe_candidate = Mock(return_value=target_commit)
    epoch = Mock(return_value=AUTHORIZATION_COMMIT_EPOCH)
    forbidden = Mock(side_effect=AssertionError("authorization renderer reached side effect"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "_observe_g2_adjoint_authorization_candidate_commit",
        observe_candidate,
    )
    monkeypatch.setattr(runner, "_commit_epoch", epoch)
    for name in (
        "build_g2_adjoint_numerical_graph",
        "build_g2_adjoint_scientific_computation",
        "create_g2_adjoint_attempt_marker",
        "create_g2_adjoint_staging_directory",
        "write_canonical_g2_adjoint_archive",
        "_write_array_member",
        "_write_text_file",
        "write_g2_adjoint_metadata",
        "write_g2_adjoint_report",
        "seal_and_publish_g2_adjoint_checkpoint",
        "_publish_g2_adjoint_checkpoint",
        "_raw_git",
        "_run_raw_git",
        "run_g2_adjoint_manifold",
    ):
        monkeypatch.setattr(runner, name, forbidden)
    canonical_paths = (
        Path(G2_ADJOINT_PRODUCTION_ROOT) / G2_ADJOINT_ATTEMPT_MARKER_PATH,
        Path(G2_ADJOINT_PRODUCTION_ROOT) / G2_ADJOINT_CHECKPOINT_DIRECTORY,
        Path(G2_ADJOINT_PYCACHE_PREFIX),
    )
    refs_before = subprocess.run(
        ("git", "show-ref"),
        cwd=repository,
        check=False,
        capture_output=True,
    ).stdout
    objects_before = subprocess.run(
        ("git", "count-objects", "-v"),
        cwd=repository,
        check=True,
        capture_output=True,
    ).stdout
    absence_before = tuple(path.exists() or path.is_symlink() for path in canonical_paths)

    manifest = runner.build_g2_adjoint_authorization_manifest()
    raw_tag = runner.render_g2_adjoint_authorization_candidate()

    assert manifest == retained.authorization.raw_tag.manifest
    assert raw_tag == retained.authorization.raw_tag.raw_tag_bytes
    assert observe_candidate.call_count == 5
    assert epoch.call_count == 1
    assert tuple(path.exists() or path.is_symlink() for path in canonical_paths) == absence_before
    assert (
        subprocess.run(
            ("git", "show-ref"),
            cwd=repository,
            check=False,
            capture_output=True,
        ).stdout
        == refs_before
    )
    assert (
        subprocess.run(
            ("git", "count-objects", "-v"),
            cwd=repository,
            check=True,
            capture_output=True,
        ).stdout
        == objects_before
    )
    assert capsysbinary.readouterr() == (b"", b"")
    forbidden.assert_not_called()


def test_authorization_candidate_cli_routing_is_stdout_only_with_renderer_mocked(
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
) -> None:
    payload = b"mocked raw authorization tag\n"
    renderer = Mock(return_value=payload)
    forbidden = Mock(side_effect=AssertionError("wrong CLI mode reached"))
    monkeypatch.setattr(runner, "render_g2_adjoint_authorization_candidate", renderer)
    monkeypatch.setattr(runner, "render_g2_adjoint_final_literals", forbidden)
    monkeypatch.setattr(runner, "run_g2_adjoint_manifold", forbidden)

    assert runner.main(("--render-authorization-candidate",)) == 0

    captured = capsysbinary.readouterr()
    assert captured.out == payload
    assert captured.err == b""
    renderer.assert_called_once_with()
    forbidden.assert_not_called()


@pytest.mark.parametrize(
    "other_mode",
    ("--render-final-literals", "--output-directory", "--replay-checkpoint"),
)
def test_authorization_candidate_cli_rejects_every_other_mode(
    other_mode: Literal[
        "--render-final-literals",
        "--output-directory",
        "--replay-checkpoint",
    ],
) -> None:
    arguments = ["--render-authorization-candidate", other_mode]
    if other_mode in ("--output-directory", "--replay-checkpoint"):
        arguments.append(G2_ADJOINT_CHECKPOINT_DIRECTORY)

    with pytest.raises(SystemExit) as rejection:
        runner.parse_g2_adjoint_cli_arguments(tuple(arguments))

    assert rejection.value.code == 2


def test_gate8a_fixture_dependency_is_regenerated_and_byte_exact() -> None:
    evidence, _ = runner.load_and_verify_gate8a_fixture_dependency(runner.PROJECT_ROOT)
    gate8a, members = runner.build_g2_adjoint_fixture_members(runner.frozen_g2_adjoint_config())

    assert tuple(member.name for member in evidence.members) == (
        "nonlinear_direction_hat",
        "nonlinear_initial_hat",
        "shear_direction_hat",
        "shear_initial_hat",
    )
    assert tuple(runner._field_digest(field) for _, field in gate8a) == tuple(
        member.byte_sha256 for member in evidence.members
    )
    structures = runner._fixture_structure_fields(members)
    assert tuple(item.structure_id for item in structures) == (
        "structure:nonlinear_direction",
        "structure:nonlinear_initial",
        "structure:shear_direction",
        "structure:shear_initial",
        "structure:connected_rank_three_probe",
        "structure:sparse_sine_shear",
        "structure:sparse_cosine_shear",
    )
    assert all(
        isinstance(item.retention, G2AdjointArchivedStructureRetention) for item in structures
    )


def test_connected_probe_uses_frozen_one_pass_normalization() -> None:
    construction = runner.build_connected_rank_three_probe(runner.frozen_g2_adjoint_config())

    assert construction.evidence.construction_passed
    assert construction.evidence.raw_projected_enstrophy == pytest.approx(
        55.46021667115018,
        rel=0.0,
        abs=0.0,
    )
    assert construction.evidence.normalization_scale.hex() == "0x1.57c15001f7a41p+0"
    assert construction.evidence.post_projection_enstrophy == pytest.approx(
        99.99999999999999,
        rel=0.0,
        abs=0.0,
    )


def test_terminal_covector_retraction_and_h1_geometry_are_independent() -> None:
    config = runner.frozen_g2_adjoint_config().integrations[0]
    operators = SpectralOperators(config)
    base = _field(operators)
    raw = np.zeros_like(base)
    raw[0, 0, 1, 0] = 0.5
    raw[0, 0, -1, 0] = 0.5
    normal = runner.terminal_enstrophy_covector(operators, base)
    tangent = runner.retraction_derivative(operators, base, raw)
    direction = runner.normalize_tangent_enstrophy(operators, tangent)

    assert runner.enstrophy(operators, base) == pytest.approx(np.pi**2, rel=2.0e-15)
    assert operators.energy_inner_product(normal, tangent) == pytest.approx(0.0, abs=1.0e-15)
    assert runner.enstrophy(operators, direction) == pytest.approx(100.0, rel=2.0e-15)
    for sign in (-1.0, 1.0):
        endpoint = runner.retract_to_enstrophy(operators, base, sign * 1.0e-4 * direction)
        assert runner.enstrophy(operators, endpoint) == pytest.approx(100.0, rel=2.0e-15)


def test_structural_evidence_uses_bitwise_positive_zero_coefficients() -> None:
    integration = runner.frozen_g2_adjoint_config().integrations[0]
    operators = SpectralOperators(integration)
    field = _field(operators)

    coordinate = G2AdjointStructureCoordinate(
        role=G2AdjointStructureRole.SPARSE_SHEAR_FIXTURE,
        fixture_id="sparse_sine_shear",
    )
    evidence = runner.structure_evidence(
        operators,
        runner._archived_structure_field(
            "structure:sparse_sine_shear",
            coordinate,
            G2AdjointStructureArchiveRole.FIXTURES,
            "sparse_sine_shear_hat",
            field,
        ),
    )

    assert evidence.passed
    mutated = field.copy()
    mutated[1, 0, 0, 0] = complex(-0.0, 0.0)
    mutant = runner.structure_evidence(
        operators,
        runner._archived_structure_field(
            "structure:sparse_sine_shear",
            coordinate,
            G2AdjointStructureArchiveRole.FIXTURES,
            "sparse_sine_shear_hat",
            mutated,
        ),
    )
    assert mutant.zero_mean_maximum == 0.0
    assert not mutant.zero_mean_exact
    assert not mutant.passed


@pytest.mark.parametrize("phase", ("sine", "cosine"))
def test_sparse_shear_coefficient_gate_is_independent_and_byte_exact(
    phase: Literal["sine", "cosine"],
) -> None:
    integration = runner.frozen_g2_adjoint_config().integrations[0]
    operators = SpectralOperators(integration)
    field = runner._sparse_shear(operators, phase)
    fixture_id = "sparse_sine_shear" if phase == "sine" else "sparse_cosine_shear"

    exact = runner.sparse_shear_coefficient_evidence(field, fixture_id, phase)

    assert exact.passed
    mutated = field.copy()
    mutated[1, 0, 0, 0] = complex(-0.0, 0.0)
    signed_zero = runner.sparse_shear_coefficient_evidence(mutated, fixture_id, phase)
    assert not signed_zero.outside_support_positive_zero
    assert not signed_zero.passed


def test_h1_projection_is_tangent_and_riesz_exact_for_each_frozen_length() -> None:
    config = runner.frozen_g2_adjoint_config().integrations[0]
    operators = SpectralOperators(config)
    _, fixture_members = runner.build_g2_adjoint_fixture_members(runner.frozen_g2_adjoint_config())
    fields = {name: field for name, _, field in fixture_members}
    base = fields["connected_rank_three_probe_hat"]
    l2_gradient = operators.project(np.roll(base, shift=1, axis=0))
    normal = runner.terminal_enstrophy_covector(operators, base)

    for length_scale in G2_ADJOINT_H1_LENGTHS:
        geometry = runner.h1_projected_gradient(
            operators,
            config.run_id,
            base,
            l2_gradient,
            length_scale,
        )
        assert operators.energy_inner_product(
            normal,
            geometry.projected_gradient,
        ) == pytest.approx(0.0, abs=2.0e-12)
        np.testing.assert_allclose(
            runner.h1_apply(operators, geometry.riesz_gradient, length_scale),
            operators.project(l2_gradient),
            rtol=2.0e-15,
            atol=2.0e-15,
        )
        np.testing.assert_allclose(
            geometry.retraction_derivative,
            geometry.projected_gradient,
            rtol=2.0e-13,
            atol=2.0e-13,
        )
        assert geometry.normalized is not None
        assert geometry.normalized.evidence.construction_passed


@pytest.mark.parametrize("schedule_index", (0, 1, 2))
def test_unit_shear_reverse_is_exact_and_structural_on_every_schedule(
    schedule_index: Literal[0, 1, 2],
) -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, fixtures = runner.build_g2_adjoint_fixture_members(config)
    shear = {name: field for name, field in gate8a}["shear_initial_hat"]
    fixture_fields = {name: field for name, _, field in fixtures}
    integration = config.integrations[schedule_index]

    controls = runner.shear_controls(
        integration,
        runner.unit_shear_control(integration, shear),
        shear,
        fixture_fields["sparse_sine_shear_hat"],
        fixture_fields["sparse_cosine_shear_hat"],
    )
    control = controls.unit

    assert control.field_identity.passed
    assert control.exact_target.passed
    assert all(item.passed for item in controls.analytic_zeros)
    assert all(item.passed for item in controls.exact_targets)
    assert tuple(item.length_scale for item in controls.analytic_zeros) == (
        None,
        *G2_ADJOINT_H1_LENGTHS,
        None,
    )
    for role, fields in (
        (G2AdjointStructureRole.SHEAR_FORWARD_STATE, control.forward.states),
        (G2AdjointStructureRole.SHEAR_FORWARD_TANGENT, control.forward.tangents),
        (G2AdjointStructureRole.SHEAR_REVERSE_COVECTOR, control.reverse.covectors),
    ):
        for step_index, field in enumerate(fields):
            coordinate = G2AdjointStructureCoordinate(
                role=role,
                schedule_run_id=integration.run_id,
                step_index=step_index,
            )
            structure = runner._regenerated_structure_field(
                f"structure:shear_control_{schedule_index}_{role.value}_{step_index}",
                coordinate,
                field,
            )
            assert runner.structure_evidence(
                SpectralOperators(integration),
                structure,
            ).passed


def test_reverse_trajectory_recomputes_every_accepted_state_exactly() -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, fixtures = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    probe = {name: field for name, _, field in fixtures}["connected_rank_three_probe_hat"]
    integration = config.integrations[0]
    forward = runner.integrate_forward_trajectory(
        integration,
        gate8a_fields["nonlinear_initial_hat"],
        gate8a_fields["nonlinear_direction_hat"],
    )

    reverse = runner.reverse_trajectory(
        integration,
        forward,
        probe,
        G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
        f"{integration.run_id}_arbitrary",
    )

    assert len(forward.states) == integration.step_count + 1
    assert len(reverse.covectors) == integration.step_count + 1
    assert tuple(item.step_index for item in reverse.digest.reverse_steps) == tuple(
        range(integration.step_count - 1, -1, -1)
    )
    tangent_pairing = SpectralOperators(integration).energy_inner_product(
        probe,
        forward.tangents[-1],
    )
    reverse_pairing = SpectralOperators(integration).energy_inner_product(
        reverse.covectors[0],
        forward.tangents[0],
    )
    assert tangent_pairing == pytest.approx(reverse_pairing, rel=1.0e-12)


def test_actual_projected_directions_form_complete_cross_metric_matrix() -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, _ = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    integration = config.integrations[0]
    operators = SpectralOperators(integration)
    initial = gate8a_fields["nonlinear_initial_hat"]
    raw = gate8a_fields["nonlinear_direction_hat"]
    forward = runner.integrate_forward_trajectory(integration, initial, raw)
    terminal = runner.terminal_enstrophy_covector(operators, forward.states[-1])
    reverse = runner.reverse_trajectory(
        integration,
        forward,
        terminal,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        f"{integration.run_id}_objective",
    )
    token = runner._member_token(integration.run_id)
    raw_tangent = runner.retraction_derivative(operators, initial, raw)
    raw_direction = runner.construct_normalized_direction(
        operators,
        runner.G2AdjointDirectionConstructionRequest(
            schedule_run_id=integration.run_id,
            length_scale=None,
            direction_id=f"{token}_d_raw",
            direction_role=G2AdjointDirectionRole.RETRACTION_D_RAW,
            source_member_name=f"{token}_t_raw_hat",
            direction_member_name=f"{token}_d_raw_hat",
            source_tangent=raw_tangent,
        ),
    )
    geometries = tuple(
        runner.h1_projected_gradient(
            operators,
            integration.run_id,
            initial,
            reverse.covectors[0],
            length_scale,
        )
        for length_scale in config.h1_length_scales
    )
    assert all(geometry.normalized is not None for geometry in geometries)
    projected_directions = tuple(
        geometry.normalized for geometry in geometries if geometry.normalized is not None
    )
    directions = (raw_direction, *projected_directions)
    riesz = tuple(
        runner.riesz_evidence(
            operators,
            integration.run_id,
            geometry,
            reverse.covectors[0],
            direction,
        )
        for geometry in geometries
        for direction in directions
    )

    assert len(riesz) == 6
    assert all(item.passed for item in riesz)
    assert tuple(item.direction_role for item in riesz[:3]) == tuple(
        item.evidence.direction_role for item in directions
    )
    assert tuple(item.direction_role for item in riesz[3:]) == tuple(
        item.evidence.direction_role for item in directions
    )
    assert raw_direction.evidence.post_projection_enstrophy == 100.00000000000003
    assert tuple(
        geometry.normalized.evidence.post_projection_enstrophy
        for geometry in geometries
        if geometry.normalized is not None
    ) == (100.00000000000006, 100.0)
    assert tuple(
        geometry.normalized.evidence.source_tangent_archive_link.byte_sha256
        for geometry in geometries
        if geometry.normalized is not None
    ) == tuple(geometry.field_evidence.projected_tangent.byte_sha256 for geometry in geometries)
    normal = runner.terminal_enstrophy_covector(operators, initial)
    tangencies = (
        runner.tangency_evidence(
            operators,
            integration.run_id,
            None,
            normal,
            raw_direction.direction,
        ),
        *(
            runner.tangency_evidence(
                operators,
                integration.run_id,
                geometry.length_scale,
                normal,
                geometry.projected_gradient,
            )
            for geometry in geometries
        ),
    )
    retractions = tuple(
        runner.retraction_evidence(
            operators,
            integration.run_id,
            initial,
            direction,
        )
        for direction in directions
    )

    assert all(item.passed for item in tangencies)
    assert all(item.passed for item in retractions)
    assert all(
        runner.tangent_projection_identity(
            operators,
            integration.run_id,
            geometry,
        ).passed
        for geometry in geometries
    )
    assert all(
        runner.gradient_nonvacuity_evidence(
            operators,
            integration.run_id,
            geometry,
        ).passed
        for geometry in geometries
    )


@pytest.mark.parametrize("schedule_index", (0, 1, 2))
def test_full_schedule_science_matrix_reconstructs(
    schedule_index: Literal[0, 1, 2],
) -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, fixture_members = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    fixture_fields = {name: field for name, _, field in fixture_members}
    probe = runner.build_connected_rank_three_probe(config)
    schedule = runner.build_g2_adjoint_schedule_numerics(
        config.integrations[schedule_index],
        gate8a_fields["nonlinear_initial_hat"],
        gate8a_fields["nonlinear_direction_hat"],
        probe.probe,
        gate8a_fields["shear_initial_hat"],
    )
    fixtures = runner.G2AdjointScienceFixtures(
        archived_shear=gate8a_fields["shear_initial_hat"],
        sparse_sine=fixture_fields["sparse_sine_shear_hat"],
        sparse_cosine=fixture_fields["sparse_cosine_shear_hat"],
        probe=probe,
    )

    evidence = runner.build_schedule_science(schedule, fixtures)

    assert tuple(
        len(group)
        for group in (
            evidence.pairings,
            evidence.tangencies,
            evidence.riesz_identities,
            evidence.field_identities,
            evidence.analytic_zero_controls,
            evidence.projected_gradient_nonvacuities,
            evidence.retractions,
            evidence.finite_differences,
            evidence.exact_targets,
        )
    ) == (6, 3, 6, 3, 4, 2, 3, 6, 5)
    assert all(item.passed for item in evidence.pairings)
    assert all(item.passed for item in evidence.riesz_identities)
    assert all(item.passed for item in evidence.retractions)
    assert all(item.passed for item in evidence.finite_differences)
    result_members = runner._schedule_result_members(schedule)
    member_names = tuple(name for name, _, _ in result_members)
    token = runner._member_token(schedule.integration.run_id)
    endpoint_names = (
        f"{token}_terminal_state_hat",
        f"{token}_terminal_tangent_hat",
        f"{token}_arbitrary_initial_covector_hat",
        f"{token}_arbitrary_terminal_covector_hat",
        f"{token}_objective_initial_covector_hat",
        f"{token}_objective_terminal_covector_hat",
        f"{token}_shear_terminal_state_hat",
        f"{token}_shear_terminal_tangent_hat",
        f"{token}_shear_initial_covector_hat",
        f"{token}_shear_terminal_covector_hat",
        f"{token}_t_raw_hat",
        f"{token}_d_raw_hat",
    )
    geometry_names = (
        f"{token}_g_h1_ell0_hat",
        f"{token}_n_h1_ell0_hat",
        f"{token}_g_m_ell0_hat",
        f"{token}_w_m_ell0_hat",
        f"{token}_d_m_ell0_hat",
        f"{token}_g_h1_ell1_hat",
        f"{token}_n_h1_ell1_hat",
        f"{token}_g_m_ell1_hat",
        f"{token}_w_m_ell1_hat",
        f"{token}_d_m_ell1_hat",
    )
    retraction_names = tuple(
        f"{token}_{direction}_retraction_{sign}_{runner._member_token(f'{epsilon:.17g}')}_hat"
        for direction in ("d_raw", "d_m_ell0", "d_m_ell1")
        for epsilon in G2_ADJOINT_EPSILONS
        for sign in ("minus", "plus")
    )
    assert member_names == (*endpoint_names, *geometry_names, *retraction_names)
    assert len(result_members) == 52
    assert all(
        disposition is G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
        for _, disposition, _ in result_members
    )
    assert not any("_state_000" in name for name in member_names)
    assert not any("_tangent_000" in name for name in member_names)
    assert not any("_covector_000" in name for name in member_names)
    all_schedule_raw_bytes = 3 * sum(field.nbytes for _, _, field in result_members)
    assert all_schedule_raw_bytes < 256 * 1024**2
    assert all_schedule_raw_bytes < 3_337_617_408 // 10
    structure_fields = runner._schedule_structure_fields(schedule, result_members)
    structure_ids = tuple(item.structure_id for item in structure_fields)
    assert len(structure_fields) == 53 + 10 * schedule.integration.step_count
    assert len(structure_ids) == len(set(structure_ids))
    assert structure_ids[:3] == (
        f"structure:{token}_state_000",
        f"structure:{token}_state_001",
        f"structure:{token}_state_002",
    )
    assert structure_ids[schedule.integration.step_count + 1] == (f"structure:{token}_tangent_000")
    assert tuple(
        structure.structure_id
        for structure in structure_fields
        if "_arbitrary_recomputed_terminal_" in structure.structure_id
    )[:2] == (
        f"structure:{token}_arbitrary_recomputed_terminal_"
        f"{schedule.integration.step_count - 1:03d}",
        f"structure:{token}_arbitrary_recomputed_terminal_"
        f"{schedule.integration.step_count - 2:03d}",
    )
    local_structure_ids = tuple(
        item.structure_id for item in structure_fields if "_one_step_" in item.structure_id
    )
    assert local_structure_ids == (
        f"structure:{token}_one_step_tangent_terminal_000",
        f"structure:{token}_one_step_initial_covector_000",
        f"structure:{token}_one_step_tangent_terminal_{schedule.integration.step_count // 2:03d}",
        f"structure:{token}_one_step_initial_covector_{schedule.integration.step_count // 2:03d}",
    )
    assert (
        tuple(
            f"{item.structure_id.removeprefix('structure:')}_hat"
            for item in structure_fields
            if "_retraction_" in item.structure_id
        )
        == retraction_names
    )
    archived_structure_names = tuple(
        item.retention.member_name
        for item in structure_fields
        if isinstance(item.retention, G2AdjointArchivedStructureRetention)
    )
    assert archived_structure_names == member_names


@pytest.mark.parametrize("step_selector", ("initial", "midpoint"))
def test_nonlinear_pairing_and_independent_scalar_difference_pass_frozen_sweep(
    step_selector: Literal["initial", "midpoint"],
) -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, fixtures = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    probe = {name: field for name, _, field in fixtures}["connected_rank_three_probe_hat"]
    integration = config.integrations[0]
    forward = runner.integrate_forward_trajectory(
        integration,
        gate8a_fields["nonlinear_initial_hat"],
        gate8a_fields["nonlinear_direction_hat"],
    )
    step_index = 0 if step_selector == "initial" else integration.step_count // 2

    pairing = runner.nonlinear_pairing(integration, forward, step_index, probe)
    finite_difference = runner.nonlinear_finite_difference_family(
        integration,
        forward,
        step_index,
        probe,
        pairing,
    )

    assert pairing.passed
    assert finite_difference.passed
    primary = next(
        sample
        for sample in finite_difference.samples
        if sample.epsilon == G2_ADJOINT_PRIMARY_EPSILON
    )
    adjacent = tuple(
        sample for sample in finite_difference.samples if sample.epsilon in config.adjacent_epsilons
    )
    assert primary.gate_margin > 0.0
    assert any(sample.gate_margin > 0.0 for sample in adjacent)


def test_reverse_trajectory_rejects_mutated_accepted_state() -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, fixtures = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    probe = {name: field for name, _, field in fixtures}["connected_rank_three_probe_hat"]
    integration = config.integrations[0]
    forward = runner.integrate_forward_trajectory(
        integration,
        gate8a_fields["nonlinear_initial_hat"],
        gate8a_fields["nonlinear_direction_hat"],
    )
    states = list(forward.states)
    mutated = states[1].copy()
    mutated[0, 0, 1, 0] = (
        np.nextafter(mutated[0, 0, 1, 0].real, np.inf) + 1j * mutated[0, 0, 1, 0].imag
    )
    states[1] = mutated
    bad_forward = runner.G2AdjointForwardTrajectory(
        states=tuple(states),
        tangents=forward.tangents,
    )

    with pytest.raises(RuntimeError, match="accepted-state reverse replay"):
        runner.reverse_trajectory(
            integration,
            bad_forward,
            probe,
            G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
            f"{integration.run_id}_arbitrary",
        )


def test_terminal_objective_pairing_and_forward_only_difference_agree() -> None:
    config = runner.frozen_g2_adjoint_config()
    gate8a, _ = runner.build_g2_adjoint_fixture_members(config)
    gate8a_fields = {name: field for name, field in gate8a}
    integration = config.integrations[0]
    operators = SpectralOperators(integration)
    forward = runner.integrate_forward_trajectory(
        integration,
        gate8a_fields["nonlinear_initial_hat"],
        gate8a_fields["nonlinear_direction_hat"],
    )
    terminal = runner.terminal_enstrophy_covector(operators, forward.states[-1])
    reverse = runner.reverse_trajectory(
        integration,
        forward,
        terminal,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        f"{integration.run_id}_objective",
    )
    pairing = runner._pairing_evidence(
        f"{integration.run_id}:trajectory:terminal_enstrophy",
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        integration,
        None,
        (
            forward.tangents[-1],
            reverse.covectors[-1],
            forward.tangents[0],
            reverse.covectors[0],
        ),
    )

    family = runner.unconstrained_objective_finite_difference_family(
        integration,
        forward,
        pairing,
    )

    assert pairing.passed
    assert family.passed
    assert family.nonvacuity_margin is not None
    assert family.nonvacuity_margin > 0.0


def test_canonical_archive_round_trips_and_is_byte_deterministic(tmp_path: Path) -> None:
    config = runner.frozen_g2_adjoint_config().integrations[0]
    field = _field(SpectralOperators(config))
    members: runner.G2AdjointFieldMembers = (
        ("sparse_sine_shear_hat", G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD, field),
    )
    first_path = tmp_path / "first.npz"
    second_path = tmp_path / "second.npz"
    artifact_path = f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}"

    first = runner.write_canonical_g2_adjoint_archive(
        first_path,
        "fixtures",
        artifact_path,
        members,
    )
    second = runner.write_canonical_g2_adjoint_archive(
        second_path,
        "fixtures",
        artifact_path,
        members,
    )

    assert first == second
    assert first_path.read_bytes() == second_path.read_bytes()
    loaded = runner.read_and_verify_g2_adjoint_archive(first, first_path)
    np.testing.assert_array_equal(loaded[0][2], field)


def test_scope_source_metadata_and_support_graph_are_deterministic(tmp_path: Path) -> None:
    first = tmp_path / "first-stage"
    second = tmp_path / "second-stage"
    first.mkdir()
    second.mkdir()
    marker_path = tmp_path / "attempt.json"
    marker_path.write_text("marker\n", encoding="utf-8")
    config = runner.frozen_g2_adjoint_config()
    ledger = _ledger(G2AdjointRunStatus.PASSED)
    field = _field(SpectralOperators(config.integrations[0]))
    members: runner.G2AdjointFieldMembers = (
        (
            "sparse_sine_shear_hat",
            G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD,
            field,
        ),
    )
    for staging in (first, second):
        runner.write_g2_adjoint_metadata(staging, config, ledger)
        runner.write_canonical_g2_adjoint_archive(
            staging / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            "fixtures",
            f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
            members,
        )
        runner.write_canonical_g2_adjoint_archive(
            staging / G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
            "results",
            f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
            members,
        )

    artifacts = runner.build_g2_adjoint_support_artifacts(first, marker_path)

    assert runner.build_g2_adjoint_scope().adjoint_limited_to_frozen_map
    assert not runner.build_g2_adjoint_scope().optimizer_certified
    assert tuple(item.path for item in runner.build_g2_adjoint_source_locks()) == tuple(
        path for _, path, _ in G2_ADJOINT_PRIMARY_SOURCE_LOCKS
    )
    assert tuple(item.role for item in artifacts) == (
        "attempt_marker",
        "config",
        "fixtures",
        "results",
        "ledger",
    )
    assert tuple(
        (first / name).read_bytes() == (second / name).read_bytes()
        for name in (
            G2_ADJOINT_CONFIG_FILENAME,
            G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
            G2_ADJOINT_LEDGER_FILENAME,
        )
    ) == (True, True, True, True)
    assert runner.g2_adjoint_report_exit_code(G2AdjointRunStatus.PASSED) == 0
    assert runner.g2_adjoint_report_exit_code(G2AdjointRunStatus.FAILED) == 1
    assert runner.g2_adjoint_report_exit_code(G2AdjointRunStatus.INFRASTRUCTURE_FAILURE) == 2


def test_replay_rejects_missing_or_symlinked_artifacts_before_numerics(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    checkpoint = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}symlinked-artifact"
    checkpoint.mkdir()
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.parent.mkdir(parents=True)
    marker.write_text("{}", encoding="utf-8")
    target = tmp_path / "target"
    target.write_text("{}", encoding="utf-8")
    (checkpoint / G2_ADJOINT_CONFIG_FILENAME).symlink_to(target)
    for filename in (
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_REPORT_FILENAME,
    ):
        (checkpoint / filename).write_bytes(b"retained test bytes\n")
    support = Mock(side_effect=AssertionError("support hashing reached symlinked artifact"))
    archive = Mock(side_effect=AssertionError("archive replay reached symlinked artifact"))
    numerics = Mock(side_effect=AssertionError("science reached symlinked artifact"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "_require_g2_adjoint_support_artifact", support)
    monkeypatch.setattr(runner, "read_and_verify_g2_adjoint_archive", archive)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="regular retained artifact"):
        runner.replay_g2_adjoint_report(checkpoint, marker)

    support.assert_not_called()
    archive.assert_not_called()
    numerics.assert_not_called()


def test_replay_owned_paths_rejects_non_root_staging_identity(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.parent.mkdir(parents=True)
    marker.write_bytes(b"marker")
    outside = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}outside"
    outside.mkdir()
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    with pytest.raises(RuntimeError, match="checkpoint path identity drifted"):
        runner._actual_g2_adjoint_replay_owned_paths(outside, marker)


def test_replay_owned_paths_rejects_symlinked_canonical_parent(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    outside = tmp_path / "outside"
    (outside / "runs").mkdir(parents=True)
    (repository / "research").symlink_to(outside, target_is_directory=True)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.write_bytes(b"marker")
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    with pytest.raises(RuntimeError, match="marker path identity drifted"):
        runner._actual_g2_adjoint_replay_owned_paths(checkpoint, marker)


def test_canonical_replay_rejects_external_checkpoint_symlink_before_any_retained_read(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    runs = repository / "research" / "runs"
    runs.mkdir(parents=True)
    outside_checkpoint = tmp_path / "external-checkpoint-copy"
    outside_checkpoint.mkdir()
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_REPORT_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (outside_checkpoint / name).write_bytes(b"external retained bytes\n")
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    checkpoint.symlink_to(outside_checkpoint, target_is_directory=True)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.write_bytes(b"external-copy marker bytes\n")
    retained_read = Mock(
        side_effect=AssertionError("retained bytes read through checkpoint symlink")
    )
    support = Mock(side_effect=AssertionError("support hashing reached checkpoint symlink"))
    archive = Mock(side_effect=AssertionError("archive replay reached checkpoint symlink"))
    numerics = Mock(side_effect=AssertionError("science reached checkpoint symlink"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(Path, "read_bytes", retained_read)
    monkeypatch.setattr(runner, "_require_g2_adjoint_support_artifact", support)
    monkeypatch.setattr(runner, "read_and_verify_g2_adjoint_archive", archive)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="canonical checkpoint path identity drifted"):
        runner.replay_g2_adjoint_report(checkpoint, marker)

    retained_read.assert_not_called()
    support.assert_not_called()
    archive.assert_not_called()
    numerics.assert_not_called()
    assert checkpoint.is_symlink()


def test_external_authorization_rejects_missing_tag_in_disposable_repository(
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    _test_git(repository, ("init", "--quiet"))
    _test_git(repository, ("config", "user.name", "Gate 8B Test"))
    _test_git(repository, ("config", "user.email", "gate8b-test@invalid"))
    _test_git(repository, ("commit", "--quiet", "--allow-empty", "-m", "target"))
    target = _test_git(repository, ("rev-parse", "HEAD")).decode().strip()
    _test_git(repository, ("checkout", "--quiet", "--detach", target))
    original_cwd = Path.cwd()
    os.chdir(repository)
    try:
        with pytest.raises(RuntimeError, match="raw Git observation failed"):
            runner.observe_g2_adjoint_external_authorization(
                runner._G2AdjointAuthorizationObservationRequest(
                    repository_root=repository,
                )
            )
    finally:
        os.chdir(original_cwd)


def test_external_authorization_accepts_exact_preflight_and_owned_post_marker_state(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}authorized"
    staging.mkdir()
    (staging / "partial").write_bytes(b"staged")
    original_cwd = Path.cwd()
    os.chdir(repository)
    try:
        observed = runner.observe_g2_adjoint_external_authorization(
            runner._G2AdjointAuthorizationObservationRequest(
                repository_root=repository,
                owned_paths=(
                    G2_ADJOINT_ATTEMPT_MARKER_PATH,
                    staging.name,
                    retained.checkpoint.name,
                    G2_ADJOINT_CHECKPOINT_DIRECTORY,
                ),
            )
        )
    finally:
        os.chdir(original_cwd)
        shutil.rmtree(staging)
    assert observed == retained.authorization


@pytest.mark.parametrize("preserved_file_index", range(7))
@pytest.mark.parametrize(
    "mutation_kind",
    ("byte_change", "length_change", "removal", "symlink"),
)
def test_production_v1_preserved_file_matrix_rejects_after_marker_before_science(
    preserved_file_index: int,
    mutation_kind: _V1PreservedFileMutation,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "repository"
    _copy_authorized_repository_without_v2_artifacts(retained, repository)
    lock = retained.authorization.raw_tag.manifest.v1_preservation.preserved_files[
        preserved_file_index
    ]
    path = repository.joinpath(*Path(lock.path).parts)
    path.unlink()
    if mutation_kind == "byte_change":
        with path.open("wb") as handle:
            handle.write(b"X")
            handle.truncate(lock.byte_length)
        assert path.stat().st_size == lock.byte_length
    elif mutation_kind == "length_change":
        path.write_bytes(b"X")
        assert path.stat().st_size != lock.byte_length
    elif mutation_kind == "symlink":
        path.symlink_to(repository / "missing-v1-evidence")

    _assert_v1_mutation_rejected_after_marker_before_science(repository, monkeypatch)


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "absent_ref",
        "moved_ref",
        "lightweight_tag",
        "wrong_peel",
        "raw_tag",
        "f1",
        "m1",
        "closure_digest",
        "historical_empty_directory",
        "historical_regular_file",
        "historical_dangling_symlink",
    ),
)
def test_production_v1_identity_matrix_rejects_after_marker_before_science(
    mutation_kind: _V1IdentityMutation,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "repository"
    _copy_authorized_repository_without_v2_artifacts(retained, repository)
    locks = retained.authorization.raw_tag.manifest.v1_preservation
    raw_v1_tag = _test_git(repository, ("cat-file", "tag", G2_ADJOINT_V1_TAG_OBJECT_ID))
    if mutation_kind == "absent_ref":
        _test_git(repository, ("update-ref", "-d", G2_ADJOINT_V1_AUTHORIZATION_REF))
    elif mutation_kind == "moved_ref":
        _set_v1_authorization_ref(repository, retained.authorization.observation.target_commit)
    elif mutation_kind == "lightweight_tag":
        _set_v1_authorization_ref(repository, G2_ADJOINT_V1_PRODUCTION_COMMIT)
    elif mutation_kind == "wrong_peel":
        wrong_target = retained.authorization.observation.target_commit.encode("ascii")
        mutated_tag = raw_v1_tag.replace(
            f"object {G2_ADJOINT_V1_PRODUCTION_COMMIT}".encode("ascii"),
            b"object " + wrong_target,
            1,
        )
        _set_v1_authorization_ref(repository, _write_raw_tag_object(repository, mutated_tag))
    elif mutation_kind == "raw_tag":
        _set_v1_authorization_ref(
            repository,
            _write_raw_tag_object(repository, raw_v1_tag + b"hostile\n"),
        )
    elif mutation_kind == "f1":
        final_literals = repository.joinpath(*Path(locks.final_literals_path).parts)
        final_literals.unlink()
        final_literals.write_bytes(b"hostile v1 final literals\n")
    elif mutation_kind in ("m1", "closure_digest"):
        headers, message = raw_v1_tag.split(b"\n\n", maxsplit=1)
        manifest_document = cast(dict[str, object], json.loads(message))
        if mutation_kind == "m1":
            manifest_document["run_id"] = "g2-adjoint-manifold-hostile"
        else:
            manifest_document["source_closure_sha256"] = "0" * 64
        mutated_message = json.dumps(
            manifest_document,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        mutated_tag = headers + b"\n\n" + mutated_message + b"\n"
        _set_v1_authorization_ref(repository, _write_raw_tag_object(repository, mutated_tag))
    else:
        historical_stage = repository / locks.historical_staging_path
        if mutation_kind == "historical_empty_directory":
            historical_stage.mkdir()
        elif mutation_kind == "historical_regular_file":
            historical_stage.write_bytes(b"hostile historical v1 stage\n")
        else:
            historical_stage.symlink_to(repository / "missing-v1-stage-target")

    _assert_v1_mutation_rejected_after_marker_before_science(repository, monkeypatch)


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "production_commit",
        "evidence_commit",
        "final_literals_path",
        "final_literals_digest",
        "final_literals_payload_digest",
        "final_literals_payload_length",
        "manifest_digest",
        "authorization_ref",
        "authorization_tag_name",
        "tag_object_id",
        "raw_tag_digest",
        "source_closure_count",
        "source_closure_digest",
        "historical_staging_path",
        "preserved_files",
    ),
)
def test_signed_v2_manifest_rejects_every_v1_preservation_lock_mutation_before_staging(
    mutation_kind: _SignedV1PreservationMutation,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "repository"
    _copy_authorized_repository_without_v2_artifacts(retained, repository)
    document = retained.authorization.raw_tag.manifest.model_dump(mode="json")
    preservation = cast(dict[str, object], document["v1_preservation"])
    scalar_mutations: dict[_SignedV1PreservationMutation, tuple[str, object]] = {
        "production_commit": ("production_commit", "0" * 40),
        "evidence_commit": ("evidence_commit", "1" * 40),
        "final_literals_path": ("final_literals_path", "hostile-v1-final-literals.md"),
        "final_literals_digest": ("final_literals_sha256", "0" * 64),
        "final_literals_payload_digest": ("final_literals_payload_sha256", "1" * 64),
        "final_literals_payload_length": (
            "final_literals_payload_length",
            cast(int, preservation["final_literals_payload_length"]) + 1,
        ),
        "manifest_digest": ("manifest_sha256", "2" * 64),
        "authorization_ref": ("authorization_ref", "refs/tags/hostile-v1"),
        "authorization_tag_name": ("authorization_tag_name", "hostile-v1"),
        "tag_object_id": ("tag_object_id", "2" * 40),
        "raw_tag_digest": ("raw_tag_sha256", "3" * 64),
        "source_closure_count": (
            "source_closure_count",
            cast(int, preservation["source_closure_count"]) + 1,
        ),
        "source_closure_digest": ("source_closure_sha256", "4" * 64),
        "historical_staging_path": (
            "historical_staging_path",
            ".g2-adjoint-manifold-stage-hostile",
        ),
        "preserved_files": ("preserved_files", ()),
    }
    field_name, hostile_value = scalar_mutations[mutation_kind]
    assert preservation[field_name] != hostile_value
    preservation[field_name] = hostile_value
    headers, _ = retained.authorization.raw_tag.raw_tag_bytes.split(b"\n\n", maxsplit=1)
    mutated_tag = (
        headers
        + b"\n\n"
        + json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        + b"\n"
    )
    canonical_tag = retained.authorization.raw_tag.raw_tag_bytes
    assert mutated_tag != canonical_tag
    mutated_id = _write_raw_tag_object(repository, mutated_tag)
    assert mutated_id != retained.authorization.observation.tag_object_id
    _set_authorization_ref(repository, mutated_id)
    staging_builder = Mock(side_effect=AssertionError("staging reached after signed v1 drift"))
    numerical_builder = Mock(side_effect=AssertionError("science reached after signed v1 drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained.final_literal_authority,
    )
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)

    try:
        with pytest.raises(
            RuntimeError,
            match="authorization manifest is not strict JSON",
        ) as rejection:
            runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))
    finally:
        _set_authorization_ref(repository, retained.authorization.observation.tag_object_id)

    assert isinstance(rejection.value.__cause__, ValidationError)
    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()


def test_external_authorization_rejects_nested_repository_root(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    nested = retained_replay_checkpoint.authorization_repository / "nested"
    nested.mkdir()
    original_cwd = Path.cwd()
    os.chdir(nested)
    try:
        with pytest.raises(RuntimeError, match="Git top level drifted"):
            runner.observe_g2_adjoint_external_authorization(
                runner._G2AdjointAuthorizationObservationRequest(
                    repository_root=nested,
                )
            )
    finally:
        os.chdir(original_cwd)
        nested.rmdir()


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "missing",
        "lightweight",
        "symbolic",
        "wrong_name",
        "attached_head",
        "extra_tag",
    ),
)
def test_external_authorization_rejects_ref_and_head_mutations(
    mutation_kind: Literal[
        "missing",
        "lightweight",
        "symbolic",
        "wrong_name",
        "attached_head",
        "extra_tag",
    ],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    tag_object_id = retained.authorization.observation.tag_object_id
    target_commit = retained.authorization.observation.target_commit
    extra_ref = "refs/tags/g2-adjoint-hostile-extra"
    try:
        if mutation_kind == "missing":
            _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
        elif mutation_kind == "lightweight":
            _set_authorization_ref(repository, target_commit)
        elif mutation_kind == "symbolic":
            _test_git(repository, ("update-ref", extra_ref, tag_object_id))
            _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
            _test_git(repository, ("symbolic-ref", G2_ADJOINT_AUTHORIZATION_REF, extra_ref))
        elif mutation_kind == "wrong_name":
            _test_git(repository, ("update-ref", extra_ref, tag_object_id))
            _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
        elif mutation_kind == "attached_head":
            _test_git(repository, ("switch", "--quiet", "-c", "hostile-attached"))
        else:
            _test_git(repository, ("update-ref", extra_ref, target_commit))
        with pytest.raises(RuntimeError):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
            )
    finally:
        if mutation_kind == "attached_head":
            _test_git(repository, ("checkout", "--quiet", "--detach", target_commit))
            _test_git(repository, ("branch", "-D", "hostile-attached"))
        else:
            if mutation_kind == "symbolic":
                _test_git(
                    repository,
                    ("symbolic-ref", "--delete", G2_ADJOINT_AUTHORIZATION_REF),
                )
            _set_authorization_ref(repository, tag_object_id)
            _test_git(repository, ("update-ref", "-d", extra_ref))


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "missing_header",
        "reordered_header",
        "extra_header",
        "wrong_type_header",
        "nested_target",
        "tagger",
        "epoch",
        "offset",
        "crlf",
        "extra_newline",
        "signature",
        "noncanonical_json",
        "duplicate_json",
        "unknown_json",
        "trailing_bytes",
    ),
)
def test_external_authorization_rejects_raw_tag_mutations(
    mutation_kind: Literal[
        "missing_header",
        "reordered_header",
        "extra_header",
        "wrong_type_header",
        "nested_target",
        "tagger",
        "epoch",
        "offset",
        "crlf",
        "extra_newline",
        "signature",
        "noncanonical_json",
        "duplicate_json",
        "unknown_json",
        "trailing_bytes",
    ],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    canonical_id = retained.authorization.observation.tag_object_id
    raw_tag = retained.authorization.raw_tag.raw_tag_bytes
    if mutation_kind == "missing_header":
        mutated = raw_tag.replace(b"type commit\n", b"", 1)
    elif mutation_kind == "reordered_header":
        mutated = raw_tag.replace(
            b"type commit\ntag g2-adjoint-manifold-v2-production-authorization\n",
            b"tag g2-adjoint-manifold-v2-production-authorization\ntype commit\n",
            1,
        )
    elif mutation_kind == "extra_header":
        mutated = raw_tag.replace(b"type commit\n", b"type commit\nencoding UTF-8\n", 1)
    elif mutation_kind == "wrong_type_header":
        mutated = raw_tag.replace(b"type commit\n", b"type blob\n", 1)
    elif mutation_kind == "nested_target":
        target = retained.authorization.observation.target_commit.encode()
        mutated = raw_tag.replace(b"object " + target, b"object " + canonical_id.encode(), 1)
    elif mutation_kind == "tagger":
        canonical_tagger = f"tagger {G2_ADJOINT_AUTHORIZATION_TAGGER} ".encode()
        mutated = raw_tag.replace(
            canonical_tagger,
            b"tagger Gate 8B v2 Drift <gate8b-v2-drift@invalid> ",
            1,
        )
    elif mutation_kind == "epoch":
        mutated = raw_tag.replace(
            str(AUTHORIZATION_COMMIT_EPOCH).encode(),
            str(AUTHORIZATION_COMMIT_EPOCH + 1).encode(),
            1,
        )
    elif mutation_kind == "offset":
        mutated = raw_tag.replace(b" +0000\n\n", b" -0400\n\n", 1)
    elif mutation_kind == "crlf":
        mutated = raw_tag.replace(b"\n", b"\r\n")
    elif mutation_kind == "extra_newline":
        mutated = raw_tag + b"\n"
    elif mutation_kind == "signature":
        mutated = raw_tag + b"-----BEGIN PGP SIGNATURE-----\n"
    elif mutation_kind == "noncanonical_json":
        mutated = raw_tag.replace(b"\n\n{", b"\n\n{ ", 1)
    elif mutation_kind == "duplicate_json":
        mutated = raw_tag.replace(
            b'"run_id":"g2-adjoint-manifold-v2",',
            b'"run_id":"g2-adjoint-manifold-v2","run_id":"g2-adjoint-manifold-v2",',
            1,
        )
    elif mutation_kind == "unknown_json":
        mutated = raw_tag[:-2] + b',"unknown":true}\n'
    else:
        mutated = raw_tag + b"trailing"
    assert mutated != raw_tag
    mutated_id = _write_raw_tag_object(repository, mutated)
    assert mutated_id != canonical_id
    try:
        _write_authorization_ref_unchecked(repository, mutated_id)
        with pytest.raises((RuntimeError, ValidationError)):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
            )
    finally:
        _set_authorization_ref(repository, canonical_id)


@pytest.mark.parametrize(
    ("mutation_kind", "expected_locus"),
    (
        ("final_path_a6", "final_literals_amendment_path"),
        ("final_path_a7", "final_literals_amendment_path"),
        ("source_omit_a6", "source closure path sequence drifted"),
        ("source_omit_a7", "source closure path sequence drifted"),
        ("source_omit_a8", "source closure path sequence drifted"),
        ("locks_omit_a6", "effective-plan lock order drifted"),
        ("locks_omit_a7", "effective-plan lock order drifted"),
        ("locks_omit_a8", "effective-plan lock order drifted"),
        ("locks_duplicate_a6", "effective-plan lock order drifted"),
        ("locks_duplicate_a7", "effective-plan lock order drifted"),
        ("locks_duplicate_a8", "effective-plan lock order drifted"),
        ("locks_reverse_a6_a7", "effective-plan lock order drifted"),
        ("locks_reverse_a7_a8", "effective-plan lock order drifted"),
    ),
)
def test_external_authorization_rejects_final_amendment_and_effective_lock_mutations(
    mutation_kind: _AuthorizationFinalPlanMutation,
    expected_locus: _AuthorizationRejectionLocus,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint.authorization
    repository = tmp_path / "authorization-repository"
    shutil.copytree(retained_replay_checkpoint.authorization_repository, repository)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.unlink()
    shutil.rmtree(repository / retained_replay_checkpoint.checkpoint.name)
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    assert not marker.exists()
    assert not checkpoint.exists()
    canonical_id = retained.observation.tag_object_id
    manifest = retained.raw_tag.manifest
    document = manifest.model_dump(mode="json")
    source_closure = manifest.source_closure
    plan_locks = manifest.effective_plan_locks
    amendment_6_lock = next(
        item for item in plan_locks if item.path == AUTHORIZATION_AMENDMENT_6_PATH
    )
    amendment_7_lock = next(
        item for item in plan_locks if item.path == AUTHORIZATION_AMENDMENT_7_PATH
    )
    amendment_8_lock = next(
        item for item in plan_locks if item.path == AUTHORIZATION_AMENDMENT_8_PATH
    )

    if mutation_kind.startswith("final_path_"):
        replacement = amendment_6_lock if mutation_kind == "final_path_a6" else amendment_7_lock
        document["final_literals_amendment_path"] = replacement.path
        document["final_literals_amendment_sha256"] = replacement.sha256
        plan_locks = (*plan_locks[:-1], replacement)
    elif mutation_kind.startswith("source_omit_"):
        omitted_path = {
            "source_omit_a6": AUTHORIZATION_AMENDMENT_6_PATH,
            "source_omit_a7": AUTHORIZATION_AMENDMENT_7_PATH,
            "source_omit_a8": AUTHORIZATION_AMENDMENT_8_PATH,
        }[mutation_kind]
        source_closure = tuple(item for item in source_closure if item.path != omitted_path)
        document["source_closure"] = tuple(item.model_dump(mode="json") for item in source_closure)
        document["source_closure_sha256"] = sha256(
            G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER.dump_json(source_closure)
        ).hexdigest()
    elif mutation_kind.startswith("locks_omit_"):
        omitted_path = {
            "locks_omit_a6": AUTHORIZATION_AMENDMENT_6_PATH,
            "locks_omit_a7": AUTHORIZATION_AMENDMENT_7_PATH,
            "locks_omit_a8": AUTHORIZATION_AMENDMENT_8_PATH,
        }[mutation_kind]
        plan_locks = tuple(item for item in plan_locks if item.path != omitted_path)
    elif mutation_kind == "locks_duplicate_a6":
        plan_locks = (*plan_locks[:-1], amendment_6_lock, amendment_8_lock)
    elif mutation_kind == "locks_duplicate_a7":
        plan_locks = (*plan_locks[:-1], amendment_7_lock, amendment_8_lock)
    elif mutation_kind == "locks_duplicate_a8":
        plan_locks = (*plan_locks, amendment_8_lock)
    elif mutation_kind == "locks_reverse_a6_a7":
        plan_locks = (
            *plan_locks[:-3],
            amendment_7_lock,
            amendment_6_lock,
            amendment_8_lock,
        )
    else:
        plan_locks = (*plan_locks[:-2], amendment_8_lock, amendment_7_lock)

    document["effective_plan_locks"] = tuple(item.model_dump(mode="json") for item in plan_locks)
    raw_tag = _raw_tag_with_manifest_document(retained, document)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    assert raw_tag != retained.raw_tag.raw_tag_bytes
    assert mutated_id != canonical_id
    staging_builder = Mock(
        side_effect=AssertionError("staging reached after invalid authorization")
    )
    numerical_builder = Mock(
        side_effect=AssertionError("numerics reached after invalid authorization")
    )
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)

    try:
        _write_authorization_ref_unchecked(repository, mutated_id)
        with pytest.raises(RuntimeError, match="manifest is not strict JSON") as rejection:
            runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))
    finally:
        _set_authorization_ref(repository, canonical_id)

    assert isinstance(rejection.value.__cause__, ValidationError)
    assert expected_locus in str(rejection.value.__cause__)
    assert marker.is_file()
    assert not marker.is_symlink()
    assert not checkpoint.exists()
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()


def test_production_rejects_structurally_valid_manifest_literal_drift_before_side_effects(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "literal-drift-authorization-repository"
    shutil.copytree(retained.authorization_repository, repository)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.unlink()
    shutil.rmtree(repository / retained.checkpoint.name)
    document = retained.authorization.raw_tag.manifest.model_dump(mode="python")
    availability_records = cast(tuple[dict[str, object], ...], document["availability_records"])
    original_scalar = cast(float, availability_records[0]["projected_tangent_enstrophy"])
    availability_records[0]["projected_tangent_enstrophy"] = original_scalar + 1.0
    mutated_manifest = G2AdjointAuthorizationManifest.model_validate(document, strict=True)
    raw_tag = mutated_manifest.raw_tag_bytes(AUTHORIZATION_COMMIT_EPOCH)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    _set_authorization_ref(repository, mutated_id)
    staging_builder = Mock(side_effect=AssertionError("staging reached after final-literal drift"))
    numerical_builder = Mock(
        side_effect=AssertionError("numerics reached after final-literal drift")
    )
    runtime_guard = Mock(side_effect=AssertionError("runtime reached after final-literal drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.chdir(repository)

    with pytest.raises(RuntimeError, match="differs from final literals"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert marker.is_file()
    assert not marker.is_symlink()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()
    runtime_guard.assert_not_called()


def test_production_rejects_signed_zero_manifest_literal_drift_before_side_effects(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "signed-zero-authorization-repository"
    shutil.copytree(retained.authorization_repository, repository)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.unlink()
    shutil.rmtree(repository / retained.checkpoint.name)
    canonical_json = retained.authorization.raw_tag.manifest.canonical_json_bytes()
    mutated_json = canonical_json.replace(
        b'"length_scale":0.0',
        b'"length_scale":-0.0',
        1,
    )
    assert mutated_json != canonical_json
    mutated_manifest = G2AdjointAuthorizationManifest.model_validate_json(
        mutated_json,
        strict=True,
    )
    assert mutated_manifest == retained.authorization.raw_tag.manifest
    assert (
        mutated_manifest.final_literal_graph().model_dump_json()
        != retained.authorization.raw_tag.manifest.final_literal_graph().model_dump_json()
    )
    raw_tag = mutated_manifest.raw_tag_bytes(AUTHORIZATION_COMMIT_EPOCH)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    _set_authorization_ref(repository, mutated_id)
    staging_builder = Mock(side_effect=AssertionError("staging reached after signed-zero drift"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached after signed-zero drift"))
    runtime_guard = Mock(side_effect=AssertionError("runtime reached after signed-zero drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.chdir(repository)

    with pytest.raises(RuntimeError, match="differs from final literals"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert marker.is_file()
    assert not marker.is_symlink()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()
    runtime_guard.assert_not_called()


@pytest.mark.parametrize("mutation_kind", ("missing", "additional", "reordered"))
def test_external_authorization_rejects_source_closure_set_and_order_mutations(
    mutation_kind: Literal["missing", "additional", "reordered"],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    canonical_id = retained.authorization.observation.tag_object_id
    canonical = retained.authorization.raw_tag.manifest.source_closure
    if mutation_kind == "missing":
        primary_path = G2_ADJOINT_PRIMARY_SOURCE_LOCKS[0][1]
        mutated = tuple(item for item in canonical if item.path != primary_path)
    elif mutation_kind == "additional":
        mutated = (
            *canonical,
            G2AdjointAuthorizationSourceFile(
                path="zz-hostile-additional-source.txt",
                sha256="0" * 64,
            ),
        )
    else:
        mutated = (canonical[1], canonical[0], *canonical[2:])
    raw_tag = _raw_tag_with_source_closure(retained.authorization, mutated)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    try:
        _write_authorization_ref_unchecked(repository, mutated_id)
        with pytest.raises((RuntimeError, ValidationError)):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
            )
    finally:
        _set_authorization_ref(repository, canonical_id)


@pytest.mark.parametrize(
    "mutation_kind",
    ("git_config", "replace_ref", "alternates", "grafts", "closure", "source_symlink"),
)
def test_external_authorization_rejects_repository_state_mutations(
    mutation_kind: Literal[
        "git_config",
        "replace_ref",
        "alternates",
        "grafts",
        "closure",
        "source_symlink",
    ],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    target_commit = retained.authorization.observation.target_commit
    common_directory = Path(
        _test_git(
            repository,
            ("rev-parse", "--path-format=absolute", "--git-common-dir"),
        )
        .decode()
        .strip()
    )
    alternate_path = common_directory / "objects/info/alternates"
    graft_path = common_directory / "info/grafts"
    source_relative = G2_ADJOINT_PREREGISTRATION_LOCKS[0][0]
    source_path = repository.joinpath(*Path(source_relative).parts)
    source_origin = runner.PROJECT_ROOT.joinpath(*Path(source_relative).parts)
    try:
        if mutation_kind == "git_config":
            _test_git(repository, ("config", "core.fsmonitor", "true"))
        elif mutation_kind == "replace_ref":
            _test_git(repository, ("update-ref", f"refs/replace/{target_commit}", target_commit))
        elif mutation_kind == "alternates":
            alternate_path.parent.mkdir(parents=True, exist_ok=True)
            alternate_path.write_bytes(b"")
        elif mutation_kind == "grafts":
            graft_path.parent.mkdir(parents=True, exist_ok=True)
            graft_path.write_bytes(b"")
        elif mutation_kind == "closure":
            source_path.unlink()
            source_path.write_bytes(b"mutated closure\n")
        else:
            source_path.unlink()
            source_path.symlink_to(source_origin)
        with pytest.raises(RuntimeError):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
            )
    finally:
        if mutation_kind == "git_config":
            _test_git(repository, ("config", "--unset", "core.fsmonitor"))
        elif mutation_kind == "replace_ref":
            _test_git(repository, ("update-ref", "-d", f"refs/replace/{target_commit}"))
        elif mutation_kind == "alternates":
            alternate_path.unlink(missing_ok=True)
        elif mutation_kind == "grafts":
            graft_path.unlink(missing_ok=True)
        elif mutation_kind in {"closure", "source_symlink"}:
            source_path.unlink()
            os.link(source_origin, source_path)


def test_external_authorization_rejects_injected_git_environment(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    with pytest.raises(RuntimeError, match="injected Git environment"):
        _observe_authorization(
            retained_replay_checkpoint.authorization_repository,
            (
                G2_ADJOINT_ATTEMPT_MARKER_PATH,
                retained_replay_checkpoint.checkpoint.name,
            ),
        )


def test_raw_git_child_environment_disables_optional_locks_without_weakening_parent_rejection(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    completed = Mock(returncode=0, stdout=b"", stderr=b"")
    subprocess_runner = Mock(return_value=completed)
    monkeypatch.setattr(subprocess, "run", subprocess_runner)

    runner._run_raw_git(
        runner._GitCommandRequest(
            repository_root=tmp_path,
            arguments=("status", "--porcelain=v1", "-z"),
        )
    )

    child_environment = cast(dict[str, str], subprocess_runner.call_args.kwargs["env"])
    assert child_environment["GIT_OPTIONAL_LOCKS"] == "0"
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    with pytest.raises(RuntimeError, match="injected Git environment"):
        runner._run_raw_git(
            runner._GitCommandRequest(
                repository_root=tmp_path,
                arguments=("status", "--porcelain=v1", "-z"),
            )
        )
    assert subprocess_runner.call_count == 1


def test_external_authorization_final_fence_rejects_mid_observation_ref_move(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    canonical_id = retained.authorization.observation.tag_object_id
    original_status = runner._authorization_git_status

    def move_ref_during_status(root: Path) -> G2AdjointGitStatusSnapshot:
        status = original_status(root)
        _set_authorization_ref(repository, retained.authorization.observation.target_commit)
        return status

    monkeypatch.setattr(runner, "_authorization_git_status", move_ref_during_status)
    try:
        with pytest.raises(RuntimeError, match="identity changed during observation"):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
            )
    finally:
        _set_authorization_ref(repository, canonical_id)


def test_external_authorization_final_status_rejects_post_snapshot_mutation(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = retained_replay_checkpoint.authorization_repository
    mutation = repository / "hostile-post-status-mutation"
    original_status = runner._authorization_git_status
    status_calls = 0

    def mutate_after_initial_status(root: Path) -> G2AdjointGitStatusSnapshot:
        nonlocal status_calls
        status = original_status(root)
        status_calls += 1
        if status_calls == 1:
            mutation.write_bytes(b"late mutation\n")
        return status

    monkeypatch.setattr(runner, "_authorization_git_status", mutate_after_initial_status)
    try:
        with pytest.raises(RuntimeError, match="Git status changed during observation"):
            _observe_authorization(
                repository,
                (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained_replay_checkpoint.checkpoint.name),
            )
    finally:
        mutation.unlink(missing_ok=True)
    assert status_calls == 2


def test_external_authorization_rejects_sha256_repository(tmp_path: Path) -> None:
    repository = tmp_path / "sha256-repository"
    repository.mkdir()
    _test_git(repository, ("init", "--quiet", "--object-format=sha256"))
    _test_git(repository, ("config", "user.name", "Gate 8B Test"))
    _test_git(repository, ("config", "user.email", "gate8b-test@invalid"))
    _test_git(repository, ("commit", "--quiet", "--allow-empty", "-m", "target"))
    target = _test_git(repository, ("rev-parse", "HEAD")).decode().strip()
    _test_git(repository, ("checkout", "--quiet", "--detach", target))
    original_cwd = Path.cwd()
    os.chdir(repository)
    try:
        with pytest.raises(RuntimeError, match="object format is not sha1"):
            runner.observe_g2_adjoint_external_authorization(
                runner._G2AdjointAuthorizationObservationRequest(
                    repository_root=repository,
                )
            )
    finally:
        os.chdir(original_cwd)


def test_real_retained_report_replays_exactly(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    retained_replay_authority: None,
) -> None:
    retained = retained_replay_checkpoint
    result_archive_size = (retained.checkpoint / G2_ADJOINT_RESULT_ARCHIVE_FILENAME).stat().st_size

    replayed = runner.replay_g2_adjoint_report(
        retained.checkpoint,
        retained.marker_path,
    )

    assert replayed == retained.report
    assert len(retained.report.payload.archives[0].members) == 10
    assert len(retained.report.payload.archives[1].members) == 156
    assert len(retained.report.payload.evidence.structures) == 2966
    assert result_archive_size < 256 * 1024**2
    assert result_archive_size < 3_337_617_408 // 10
    available = G2AdjointAvailabilityStatus.AVAILABLE
    _assert_schedule_local_availability_graph(
        retained.graph,
        retained.report.payload.evidence,
        retained.report.payload.ledger,
        ((available, available), (available, available), (available, available)),
        retained,
    )


@pytest.mark.parametrize("mutation_kind", ("working_directory", "runtime_version"))
def test_authorized_provenance_is_bound_to_full_manifest(
    mutation_kind: Literal["working_directory", "runtime_version"],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
) -> None:
    retained = retained_replay_checkpoint
    document = cast(
        dict[str, object],
        retained.report.payload.provenance.model_dump(),
    )
    if mutation_kind == "working_directory":
        process = cast(dict[str, object], document["process"])
        process["working_directory"] = "/tmp/g2-adjoint-hostile-working-directory"
    else:
        document["python_version"] = "0.0-hostile"
    mutated = G2AdjointProvenance.model_validate(document, strict=True)

    assert mutated.authorization_prepublication == retained.authorization.observation
    with pytest.raises(RuntimeError, match="provenance is not authorized"):
        runner._require_authorized_g2_adjoint_provenance(
            retained.authorization,
            mutated,
        )


@pytest.mark.parametrize(
    "expected_matrix",
    MIXED_AVAILABILITY_MATRICES,
    ids=("au-ua-uu", "ua-uu-au", "uu-au-ua"),
)
def test_public_replay_reconstructs_conditional_availability_before_final_amendment_rejection(
    expected_matrix: _AvailabilityMatrix,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = runner.frozen_g2_adjoint_config()
    original_h1_projected_gradient = runner.h1_projected_gradient
    unavailable_coordinates = {
        (integration.run_id, length_scale)
        for integration, availability_row in zip(
            config.integrations,
            expected_matrix,
            strict=True,
        )
        for length_scale, availability in zip(
            G2_ADJOINT_H1_LENGTHS,
            availability_row,
            strict=True,
        )
        if availability is G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO
    }

    def exact_zero_projected_gradient(
        operators: SpectralOperators,
        schedule_run_id: G2AdjointRunId,
        base: FourierVelocityField,
        l2_gradient: FourierVelocityField,
        length_scale: G2AdjointLengthScale,
    ) -> runner.G2AdjointGeometryFields:
        effective_gradient = l2_gradient
        if (schedule_run_id, length_scale) in unavailable_coordinates:
            effective_gradient = runner.terminal_enstrophy_covector(operators, base)
        return original_h1_projected_gradient(
            operators,
            schedule_run_id,
            base,
            effective_gradient,
            length_scale,
        )

    monkeypatch.setattr(runner, "h1_projected_gradient", exact_zero_projected_gradient)
    graph = runner.build_g2_adjoint_numerical_graph(config)
    computation = runner.build_g2_adjoint_scientific_computation(graph)
    verdict = runner.build_g2_adjoint_verdict(computation.evidence)
    status = G2AdjointRunStatus.PASSED if verdict.passed else G2AdjointRunStatus.FAILED
    ledger = runner.build_g2_adjoint_ledger(
        config,
        computation.evidence,
        verdict,
        status,
        computation.wall_times,
    )
    with pytest.raises(RuntimeError, match="output graph is not authorized"):
        runner._require_authorized_g2_adjoint_output_graph(
            retained_replay_checkpoint.authorization,
            graph,
            computation.evidence,
            ledger,
        )
    retained = _retained_checkpoint_from_graph(
        tmp_path
        / (
            "combined-availability-"
            + "-".join(
                "".join("a" if item is _AVAILABLE else "u" for item in row)
                for row in expected_matrix
            )
        ),
        config,
        graph,
        computation,
        retained_replay_checkpoint,
    )
    monkeypatch.setattr(runner, "PROJECT_ROOT", retained.authorization_repository)
    monkeypatch.chdir(retained.authorization_repository)
    assert (
        _observe_authorization(
            retained.authorization_repository,
            (G2_ADJOINT_ATTEMPT_MARKER_PATH, retained.checkpoint.name),
        )
        == retained.authorization
    )

    availability_matrix = cast(
        _AvailabilityMatrix,
        tuple(
            tuple(geometry.availability.availability for geometry in schedule.geometries)
            for schedule in graph.schedules
        ),
    )
    assert availability_matrix == expected_matrix
    assert len(graph.result_members) == 112
    assert len(computation.evidence.structures) == 2922
    assert len(computation.evidence.normalized_directions) == 5
    assert len(computation.evidence.retractions) == 5
    assert len(computation.evidence.riesz_identities) == 10
    assert len(computation.evidence.finite_differences) == 14
    assert len(retained.report.payload.ledger.rows) == 3202
    assert retained.report.status is G2AdjointRunStatus.FAILED
    _assert_schedule_local_availability_graph(
        graph,
        computation.evidence,
        retained.report.payload.ledger,
        availability_matrix,
        retained_replay_checkpoint,
    )

    output_guard = runner._require_authorized_g2_adjoint_output_graph
    guarded_graphs: list[GatePassedFlag] = []

    def reject_at_final_amendment(
        authorization: G2AdjointAuthorizationEvidence,
        reconstructed_graph: runner.G2AdjointNumericalGraph,
        reconstructed_evidence: G2AdjointScientificEvidence,
        reconstructed_ledger: G2AdjointLedgerDocument,
    ) -> GatePassedFlag:
        assert authorization == retained_replay_checkpoint.authorization
        assert runner.require_exact_g2_adjoint_members(
            reconstructed_graph.fixture_members,
            graph.fixture_members,
        )
        assert runner.require_exact_g2_adjoint_members(
            reconstructed_graph.result_members,
            graph.result_members,
        )
        assert reconstructed_evidence == computation.evidence
        assert reconstructed_ledger == retained.report.payload.ledger
        guarded_graphs.append(True)
        return output_guard(
            authorization,
            reconstructed_graph,
            reconstructed_evidence,
            reconstructed_ledger,
        )

    monkeypatch.setattr(
        runner,
        "_require_authorized_g2_adjoint_output_graph",
        reject_at_final_amendment,
    )
    with pytest.raises(RuntimeError, match="output graph is not authorized by the final amendment"):
        runner.replay_g2_adjoint_report(retained.checkpoint, retained.marker_path)

    assert guarded_graphs == [True]


def _write_rehashed_report_document(
    checkpoint: Path,
    document: dict[str, object],
    canonicalize_payload: GatePassedFlag = False,
) -> None:
    payload = cast(dict[str, object], document["payload"])
    payload_bytes = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    if canonicalize_payload:
        validated_payload = G2AdjointPayload.model_validate_json(payload_bytes, strict=True)
        payload_bytes = validated_payload.model_dump_json().encode("utf-8")
        document["payload"] = json.loads(payload_bytes)
    document["payload_sha256"] = sha256(payload_bytes).hexdigest()
    (checkpoint / G2_ADJOINT_REPORT_FILENAME).write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _report_for_staging(
    retained: G2AdjointReport,
    staging: Path,
    marker: Path,
) -> G2AdjointReport:
    provenance_document = retained.payload.provenance.model_dump()
    provenance_document["staging_artifact_directory"] = staging.name
    final_snapshot = cast(dict[str, object], provenance_document["final_snapshot"])
    marker_entry = G2AdjointGitStatusEntry(
        index_status="?",
        worktree_status="?",
        path=G2_ADJOINT_ATTEMPT_MARKER_PATH,
        source_path=None,
    )
    staged_entries = tuple(
        G2AdjointGitStatusEntry(
            index_status="?",
            worktree_status="?",
            path=f"{staging.name}/{name}",
            source_path=None,
        )
        for name in (
            G2_ADJOINT_CONFIG_FILENAME,
            G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
            G2_ADJOINT_LEDGER_FILENAME,
            G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
        )
    )
    final_snapshot["git_status"] = G2AdjointGitStatusSnapshot.from_entries(
        (*staged_entries, marker_entry)
    ).model_dump()
    provenance_document["artifacts"] = tuple(
        item.model_dump() for item in runner.build_g2_adjoint_support_artifacts(staging, marker)
    )
    provenance = G2AdjointProvenance.model_validate(provenance_document, strict=True)
    payload_document = retained.payload.model_dump()
    payload_document["provenance"] = provenance.model_dump()
    artifact_hashes = {item.role: item.sha256 for item in provenance.artifacts}
    archive_documents = tuple(item.model_dump() for item in retained.payload.archives)
    for archive_document in archive_documents:
        archive_role = cast(Literal["fixtures", "results"], archive_document["role"])
        archive_document["sha256"] = artifact_hashes[archive_role]
    payload_document["archives"] = archive_documents
    payload = G2AdjointPayload.model_validate(payload_document, strict=True)
    return G2AdjointReport(
        schema_version="g2-adjoint-manifold-report-v2",
        status=payload.status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )


@pytest.mark.parametrize(
    ("mutation_kind", "expected_error"),
    (
        ("add", "archive member identity or order drifted"),
        ("remove", "physical structural/archive projection drifted"),
        ("reorder", "physical structural/archive projection drifted"),
    ),
)
def test_public_replay_rejects_coordinated_archive_graph_mutations(
    mutation_kind: Literal["add", "remove", "reorder"],
    expected_error: str,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    copied_replay_authority: None,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    checkpoint = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}{mutation_kind}"
    shutil.copytree(retained.checkpoint, checkpoint)
    marker = tmp_path / G2_ADJOINT_ATTEMPT_MARKER_PATH
    staged_report = _report_for_staging(retained.report, checkpoint, marker)
    members = retained.graph.result_members
    if mutation_kind == "add":
        mutated_members: runner.G2AdjointFieldMembers = (
            *members,
            (
                "unexpected_raw_hat",
                G2AdjointArchiveMemberDisposition.RAW_CONTAMINATION,
                members[0][2],
            ),
        )
    elif mutation_kind == "remove":
        mutated_members = members[:-1]
    else:
        mutated_members = (members[1], members[0], *members[2:])
    result_path = checkpoint / G2_ADJOINT_RESULT_ARCHIVE_FILENAME
    result_path.unlink()
    archive = runner.write_canonical_g2_adjoint_archive(
        result_path,
        "results",
        f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
        mutated_members,
    )
    document = cast(dict[str, object], json.loads(staged_report.model_dump_json()))
    payload = cast(dict[str, object], document["payload"])
    archives = cast(list[object], payload["archives"])
    archives[1] = archive.model_dump(mode="json")
    provenance = cast(dict[str, object], payload["provenance"])
    artifacts = cast(list[object], provenance["artifacts"])
    for raw_artifact in artifacts:
        artifact = cast(dict[str, object], raw_artifact)
        if artifact["role"] == "results":
            artifact["sha256"] = archive.sha256
    _write_rehashed_report_document(
        checkpoint,
        document,
        canonicalize_payload=mutation_kind == "add",
    )
    with pytest.raises((ValidationError, RuntimeError), match=expected_error):
        runner.replay_g2_adjoint_report(checkpoint, marker)


@pytest.mark.parametrize("family", ("arbitrary", "objective", "shear"))
def test_public_replay_rejects_coordinated_reverse_endpoint_pair_reversal(
    family: Literal["arbitrary", "objective", "shear"],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    copied_replay_authority: None,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    checkpoint = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}{family}-pair-reversal"
    shutil.copytree(retained.checkpoint, checkpoint)
    marker = tmp_path / G2_ADJOINT_ATTEMPT_MARKER_PATH
    staged_report = _report_for_staging(retained.report, checkpoint, marker)
    run_token = runner._member_token(retained.report.payload.config.integrations[0].run_id)
    initial_name = f"{run_token}_{family}_initial_covector_hat"
    terminal_name = f"{run_token}_{family}_terminal_covector_hat"
    mutated_members = list(retained.graph.result_members)
    initial_index = next(
        index for index, (name, _, _) in enumerate(mutated_members) if name == initial_name
    )
    terminal_index = next(
        index for index, (name, _, _) in enumerate(mutated_members) if name == terminal_name
    )
    assert terminal_index == initial_index + 1
    mutated_members[initial_index], mutated_members[terminal_index] = (
        mutated_members[terminal_index],
        mutated_members[initial_index],
    )
    result_path = checkpoint / G2_ADJOINT_RESULT_ARCHIVE_FILENAME
    result_path.unlink()
    archive = runner.write_canonical_g2_adjoint_archive(
        result_path,
        "results",
        f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
        tuple(mutated_members),
    )
    document = cast(dict[str, object], json.loads(staged_report.model_dump_json()))
    payload = cast(dict[str, object], document["payload"])
    archives = cast(list[object], payload["archives"])
    archives[1] = archive.model_dump(mode="json")
    provenance = cast(dict[str, object], payload["provenance"])
    artifacts = cast(list[object], provenance["artifacts"])
    for raw_artifact in artifacts:
        artifact = cast(dict[str, object], raw_artifact)
        if artifact["role"] == "results":
            artifact["sha256"] = archive.sha256
    evidence = cast(dict[str, object], payload["evidence"])
    structures = cast(list[object], evidence["structures"])
    initial_structure_id = f"structure:{initial_name.removesuffix('_hat')}"
    terminal_structure_id = f"structure:{terminal_name.removesuffix('_hat')}"
    initial_structure_index = next(
        index
        for index, item in enumerate(structures)
        if cast(dict[str, object], item)["structure_id"] == initial_structure_id
    )
    terminal_structure_index = next(
        index
        for index, item in enumerate(structures)
        if cast(dict[str, object], item)["structure_id"] == terminal_structure_id
    )
    assert initial_structure_index < terminal_structure_index
    structures[initial_structure_index], structures[terminal_structure_index] = (
        structures[terminal_structure_index],
        structures[initial_structure_index],
    )
    ledger_document = cast(dict[str, object], payload["ledger"])
    ledger_rows = cast(list[object], ledger_document["rows"])
    initial_row_id = f"gate:structure:{initial_structure_id}"
    terminal_row_id = f"gate:structure:{terminal_structure_id}"
    initial_row_index = next(
        index
        for index, item in enumerate(ledger_rows)
        if cast(dict[str, object], item)["row_id"] == initial_row_id
    )
    terminal_row_index = next(
        index
        for index, item in enumerate(ledger_rows)
        if cast(dict[str, object], item)["row_id"] == terminal_row_id
    )
    ledger_rows[initial_row_index], ledger_rows[terminal_row_index] = (
        ledger_rows[terminal_row_index],
        ledger_rows[initial_row_index],
    )
    ledger = G2AdjointLedgerDocument.model_validate_json(
        json.dumps(ledger_document, ensure_ascii=False, separators=(",", ":")),
        strict=True,
    )
    ledger_path = checkpoint / G2_ADJOINT_LEDGER_FILENAME
    ledger_path.write_text(runner.render_g2_adjoint_ledger(ledger), encoding="utf-8")
    payload["ledger"] = ledger.model_dump(mode="json")
    mutated_artifacts = runner.build_g2_adjoint_support_artifacts(
        checkpoint,
        marker,
    )
    provenance["artifacts"] = tuple(item.model_dump(mode="json") for item in mutated_artifacts)
    original_artifact_hashes = {
        item.role: item.sha256 for item in retained.report.payload.provenance.artifacts
    }
    mutated_artifact_hashes = {item.role: item.sha256 for item in mutated_artifacts}
    report_path = checkpoint / G2_ADJOINT_REPORT_FILENAME
    original_report_hash = sha256(report_path.read_bytes()).hexdigest()
    _write_rehashed_report_document(checkpoint, document)
    recorded = runner.read_and_verify_g2_adjoint_archive(archive, result_path)

    assert tuple(item.name for item in archive.members)[initial_index : terminal_index + 1] == (
        terminal_name,
        initial_name,
    )
    assert {item.name: item.byte_sha256 for item in archive.members} == {
        item.name: item.byte_sha256 for item in retained.report.payload.archives[1].members
    }
    assert mutated_artifact_hashes["results"] != original_artifact_hashes["results"]
    assert mutated_artifact_hashes["ledger"] != original_artifact_hashes["ledger"]
    assert sha256(report_path.read_bytes()).hexdigest() != original_report_hash
    with pytest.raises(RuntimeError, match="archive member identity or order drifted"):
        runner.require_exact_g2_adjoint_members(recorded, retained.graph.result_members)
    with pytest.raises(ValidationError, match="structural coordinate enumeration drifted"):
        runner.replay_g2_adjoint_report(checkpoint, marker)


def test_public_replay_rejects_equal_byte_structural_occurrence_swap(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    copied_replay_authority: None,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    checkpoint = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}equal-byte-role-swap"
    shutil.copytree(retained.checkpoint, checkpoint)
    marker = tmp_path / G2_ADJOINT_ATTEMPT_MARKER_PATH
    staged_report = _report_for_staging(retained.report, checkpoint, marker)
    document = cast(dict[str, object], json.loads(staged_report.model_dump_json()))
    payload = cast(dict[str, object], document["payload"])
    evidence = cast(dict[str, object], payload["evidence"])
    structures = cast(list[object], evidence["structures"])
    run_id = retained.report.payload.config.integrations[0].run_id

    def structure_index(role: G2AdjointStructureRole, step_index: int) -> int:
        return next(
            index
            for index, raw_structure in enumerate(structures)
            if (
                coordinate := cast(
                    dict[str, object], cast(dict[str, object], raw_structure)["coordinate"]
                )
            )["role"]
            == role.value
            and coordinate["schedule_run_id"] == run_id
            and coordinate["step_index"] == step_index
        )

    accepted_index = structure_index(G2AdjointStructureRole.FORWARD_STATE, 1)
    recomputed_index = structure_index(G2AdjointStructureRole.ARBITRARY_RECOMPUTED_TERMINAL, 0)
    accepted = cast(dict[str, object], structures[accepted_index])
    recomputed = cast(dict[str, object], structures[recomputed_index])
    assert accepted["coefficient_byte_sha256"] == recomputed["coefficient_byte_sha256"]
    assert accepted["field_norm"] == recomputed["field_norm"]
    assert cast(dict[str, object], accepted["retention"])["retention"] == "regenerated_only"
    assert cast(dict[str, object], recomputed["retention"])["retention"] == "regenerated_only"
    accepted_structure_id = cast(str, accepted["structure_id"])
    recomputed_structure_id = cast(str, recomputed["structure_id"])
    structures[accepted_index], structures[recomputed_index] = (
        structures[recomputed_index],
        structures[accepted_index],
    )
    ledger_document = cast(dict[str, object], payload["ledger"])
    ledger_rows = cast(list[object], ledger_document["rows"])
    accepted_row_id = f"gate:structure:{accepted_structure_id}"
    recomputed_row_id = f"gate:structure:{recomputed_structure_id}"
    accepted_row_index = next(
        index
        for index, item in enumerate(ledger_rows)
        if cast(dict[str, object], item)["row_id"] == accepted_row_id
    )
    recomputed_row_index = next(
        index
        for index, item in enumerate(ledger_rows)
        if cast(dict[str, object], item)["row_id"] == recomputed_row_id
    )
    ledger_rows[accepted_row_index], ledger_rows[recomputed_row_index] = (
        ledger_rows[recomputed_row_index],
        ledger_rows[accepted_row_index],
    )
    ledger = G2AdjointLedgerDocument.model_validate_json(
        json.dumps(ledger_document, ensure_ascii=False, separators=(",", ":")),
        strict=True,
    )
    ledger_path = checkpoint / G2_ADJOINT_LEDGER_FILENAME
    ledger_path.write_text(runner.render_g2_adjoint_ledger(ledger), encoding="utf-8")
    payload["ledger"] = ledger.model_dump(mode="json")
    provenance = cast(dict[str, object], payload["provenance"])
    original_artifact_hashes = {
        item.role: item.sha256 for item in retained.report.payload.provenance.artifacts
    }
    mutated_artifacts = runner.build_g2_adjoint_support_artifacts(
        checkpoint,
        marker,
    )
    provenance["artifacts"] = tuple(item.model_dump(mode="json") for item in mutated_artifacts)
    mutated_artifact_hashes = {item.role: item.sha256 for item in mutated_artifacts}
    report_path = checkpoint / G2_ADJOINT_REPORT_FILENAME
    original_report_hash = sha256(report_path.read_bytes()).hexdigest()
    _write_rehashed_report_document(checkpoint, document)

    assert mutated_artifact_hashes["ledger"] != original_artifact_hashes["ledger"]
    assert sha256(report_path.read_bytes()).hexdigest() != original_report_hash
    with pytest.raises(ValidationError, match="structural coordinate enumeration drifted"):
        runner.replay_g2_adjoint_report(checkpoint, marker)


@pytest.mark.parametrize(
    ("mutation_kind", "expected_error"),
    (
        ("regenerated_hash", "regenerated initial structure bytes drifted"),
        ("semantic_role", "structural coordinate enumeration drifted"),
        ("availability", "projected-gradient enstrophy link drifted"),
    ),
)
def test_public_replay_rejects_rehashed_semantic_graph_mutations(
    mutation_kind: Literal["regenerated_hash", "semantic_role", "availability"],
    expected_error: str,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    copied_replay_authority: None,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    checkpoint = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}{mutation_kind}"
    shutil.copytree(retained.checkpoint, checkpoint)
    marker = tmp_path / G2_ADJOINT_ATTEMPT_MARKER_PATH
    staged_report = _report_for_staging(retained.report, checkpoint, marker)
    document = cast(dict[str, object], json.loads(staged_report.model_dump_json()))
    payload = cast(dict[str, object], document["payload"])
    evidence = cast(dict[str, object], payload["evidence"])
    if mutation_kind == "regenerated_hash":
        structures = cast(list[object], evidence["structures"])
        regenerated = next(
            cast(dict[str, object], item)
            for item in structures
            if cast(dict[str, object], cast(dict[str, object], item)["retention"])["retention"]
            == "regenerated_only"
        )
        regenerated["coefficient_byte_sha256"] = "f" * 64
    elif mutation_kind == "semantic_role":
        structures = cast(list[object], evidence["structures"])
        first = cast(dict[str, object], structures[7])
        second = cast(dict[str, object], structures[48])
        first_coordinate = cast(dict[str, object], first["coordinate"])
        second_coordinate = cast(dict[str, object], second["coordinate"])
        first_coordinate["role"], second_coordinate["role"] = (
            second_coordinate["role"],
            first_coordinate["role"],
        )
    else:
        availabilities = cast(list[object], evidence["projected_gradient_availabilities"])
        availability = cast(dict[str, object], availabilities[0])
        availability["availability"] = "unavailable_exact_zero"
        availability["projected_tangent_enstrophy"] = 0.0
        availability.pop("normalized_direction_id")
    _write_rehashed_report_document(checkpoint, document)
    with pytest.raises((ValidationError, RuntimeError), match=expected_error):
        runner.replay_g2_adjoint_report(checkpoint, marker)


def test_semantic_replay_tolerates_only_floating_values() -> None:
    tolerance = runner.frozen_g2_adjoint_config().semantic_replay_relative_tolerance

    assert runner._semantic_g2_adjoint_match(
        {"value": 1.0, "status": "passed"},
        {"value": 1.0 + 5.0e-13, "status": "passed"},
        tolerance,
    )
    assert not runner._semantic_g2_adjoint_match(
        {"value": 1.0, "status": "passed"},
        {"value": 1.0, "status": "failed"},
        tolerance,
    )
    assert not runner._semantic_g2_adjoint_match(
        {"sha256": "0" * 64},
        {"sha256": "1" * 64},
        tolerance,
    )


def test_public_replay_rejects_coherently_rehashed_coefficient_mutation(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    copied_replay_authority: None,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    checkpoint = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}coefficient"
    shutil.copytree(retained.checkpoint, checkpoint)
    marker = tmp_path / G2_ADJOINT_ATTEMPT_MARKER_PATH
    staged_report = _report_for_staging(retained.report, checkpoint, marker)
    mutated_members: list[runner.G2AdjointFieldMember] = []
    mutated_name = "raw_contaminated_state_hat"
    for name, disposition, field in retained.graph.fixture_members:
        if name != mutated_name:
            mutated_members.append((name, disposition, field))
            continue
        mutated = field.copy(order="C")
        value = mutated[0, 0, 0, 0]
        mutated[0, 0, 0, 0] = complex(np.nextafter(value.real, np.inf), value.imag)
        assert mutated.tobytes(order="C") != field.tobytes(order="C")
        mutated_members.append((name, disposition, mutated))
    fixture_path = checkpoint / G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME
    fixture_path.unlink()
    archive = runner.write_canonical_g2_adjoint_archive(
        fixture_path,
        "fixtures",
        f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
        tuple(mutated_members),
    )
    mutated_member = next(item for item in archive.members if item.name == mutated_name)
    canonical_member = next(
        item for item in retained.report.payload.archives[0].members if item.name == mutated_name
    )
    assert mutated_member.byte_sha256 != canonical_member.byte_sha256
    document = cast(dict[str, object], json.loads(staged_report.model_dump_json()))
    payload = cast(dict[str, object], document["payload"])
    archives = cast(list[object], payload["archives"])
    archives[0] = archive.model_dump(mode="json")
    provenance = cast(dict[str, object], payload["provenance"])
    artifacts = cast(list[object], provenance["artifacts"])
    for raw_artifact in artifacts:
        artifact = cast(dict[str, object], raw_artifact)
        if artifact["role"] == "fixtures":
            artifact["sha256"] = archive.sha256
    _write_rehashed_report_document(
        checkpoint,
        document,
        canonicalize_payload=True,
    )

    with pytest.raises(RuntimeError, match="archive member coefficient bytes drifted"):
        runner.replay_g2_adjoint_report(checkpoint, marker)


def test_external_authorization_rejects_real_tracked_existing_extra_source(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "coordinated-authority-repository"
    shutil.copytree(retained.authorization_repository, repository)
    retained_checkpoint = repository / retained.checkpoint.name
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    marker_path = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker_path.unlink()
    shutil.rmtree(retained_checkpoint)
    assert not checkpoint.exists()
    extra_source_relative = "coordinated-authority-input.txt"
    extra_source = repository / extra_source_relative
    extra_source.write_bytes(b"coordinated authority input\n")
    _test_git(repository, ("add", extra_source_relative))
    commit_environment = os.environ.copy()
    commit_environment["GIT_AUTHOR_DATE"] = f"@{AUTHORIZATION_COMMIT_EPOCH} +0000"
    commit_environment["GIT_COMMITTER_DATE"] = f"@{AUTHORIZATION_COMMIT_EPOCH} +0000"
    _test_git(
        repository,
        ("commit", "--quiet", "-m", "coordinated authority target"),
        environment=commit_environment,
    )
    target_commit = _test_git(repository, ("rev-parse", "HEAD")).decode().strip()
    extra_lock = G2AdjointAuthorizationSourceFile(
        path=extra_source_relative,
        sha256=sha256(extra_source.read_bytes()).hexdigest(),
    )
    source_closure = tuple(
        sorted(
            (*retained.authorization.raw_tag.manifest.source_closure, extra_lock),
            key=lambda item: item.path,
        )
    )
    manifest_document = retained.authorization.raw_tag.manifest.model_dump()
    manifest_document["target_commit"] = target_commit
    manifest_document["source_closure"] = tuple(
        item.model_dump(mode="json") for item in source_closure
    )
    manifest_document["source_closure_sha256"] = sha256(
        G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER.dump_json(source_closure)
    ).hexdigest()
    raw_tag = _raw_tag_with_manifest_document(retained.authorization, manifest_document)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    staging_builder = Mock(side_effect=AssertionError("staging reached after invalid closure"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached after invalid closure"))
    runtime_guard = Mock(side_effect=AssertionError("runtime reached after invalid closure"))
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)

    try:
        _write_authorization_ref_unchecked(repository, mutated_id)
        with pytest.raises(RuntimeError, match="manifest is not strict JSON") as rejection:
            runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))
    finally:
        _set_authorization_ref(repository, retained.authorization.observation.tag_object_id)

    assert isinstance(rejection.value.__cause__, ValidationError)
    assert "source closure path sequence drifted" in str(rejection.value.__cause__)
    assert extra_source.is_file()
    assert marker_path.is_file()
    assert not marker_path.is_symlink()
    assert not checkpoint.exists()
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()
    runtime_guard.assert_not_called()


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "working_directory",
        "operator_launcher",
        "python_executable",
        "argv_suffix",
        "orig_argv_suffix",
        "module",
        "output_path",
        "python_version",
        "numpy_version",
        "pydantic_version",
        "project_version",
        "numerical_thread_environment",
        "virtual_environment",
        "uv_cache_directory",
        "uv_executable",
        "uv_run_recursion_depth",
        "python_dont_write_bytecode",
        "python_pycache_prefix",
        "requested_worker_count",
        "effective_worker_count",
        "platform_identifier",
        "machine_identifier",
        "runtime_git_object_format",
        "manifest_git_object_format",
    ),
)
def test_production_rejects_every_signed_command_and_runtime_manifest_mutation(
    mutation_kind: _AuthorizationCommandRuntimeMutation,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "signed-runtime-mutation-repository"
    shutil.copytree(
        retained.authorization_repository,
        repository,
        copy_function=os.link,
    )
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    marker.unlink()
    shutil.rmtree(repository / retained.checkpoint.name)
    assert not checkpoint.exists()
    document = retained.authorization.raw_tag.manifest.model_dump(mode="json")
    command = cast(dict[str, object], document["production_command"])
    runtime = cast(dict[str, object], document["runtime_locks"])
    if mutation_kind in command:
        command[mutation_kind] = {
            "working_directory": "/tmp/hostile-working-directory",
            "operator_launcher": "hostile launcher",
            "python_executable": "/tmp/hostile-python",
            "argv_suffix": ["--output-directory", "research/runs/hostile"],
            "orig_argv_suffix": ["-m", "ns_persistence.experiments.hostile"],
            "module": "ns_persistence.experiments.hostile",
            "output_path": "research/runs/hostile",
        }[mutation_kind]
    elif mutation_kind == "numerical_thread_environment":
        thread_environment = cast(list[dict[str, object]], runtime[mutation_kind])
        thread_environment[0]["value"] = "2"
    elif mutation_kind == "manifest_git_object_format":
        document["git_object_format"] = "sha256"
    else:
        runtime_field = (
            "git_object_format" if mutation_kind == "runtime_git_object_format" else mutation_kind
        )
        runtime[runtime_field] = {
            "python_version": "0.0-hostile",
            "numpy_version": "0.0-hostile",
            "pydantic_version": "0.0-hostile",
            "project_version": "0.0-hostile",
            "virtual_environment": "/tmp/hostile-venv",
            "uv_cache_directory": "/tmp/hostile-uv-cache",
            "uv_executable": "/tmp/hostile/uv",
            "uv_run_recursion_depth": "2",
            "python_dont_write_bytecode": "0",
            "python_pycache_prefix": "/tmp/hostile-pycache",
            "requested_worker_count": 2,
            "effective_worker_count": 2,
            "platform_identifier": "hostile-platform",
            "machine_identifier": "hostile-machine",
            "git_object_format": "sha256",
        }[runtime_field]
    raw_tag = _raw_tag_with_manifest_document(retained.authorization, document)
    mutated_id = _write_raw_tag_object(repository, raw_tag)
    _set_authorization_ref(repository, mutated_id)
    canonical_id = retained.authorization.observation.tag_object_id
    assert (
        _test_git(
            repository,
            ("show-ref", "--verify", "--hash", G2_ADJOINT_AUTHORIZATION_REF),
        )
        .decode()
        .strip()
        == mutated_id
    )
    assert (
        _test_git(
            retained.authorization_repository,
            ("show-ref", "--verify", "--hash", G2_ADJOINT_AUTHORIZATION_REF),
        )
        .decode()
        .strip()
        == canonical_id
    )
    staging_builder = Mock(side_effect=AssertionError("staging reached after signed drift"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached after signed drift"))
    runtime_guard = Mock(side_effect=AssertionError("runtime reached after signed drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging_builder)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)
    monkeypatch.chdir(repository)

    with pytest.raises((RuntimeError, ValidationError)):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert marker.is_file()
    assert not marker.is_symlink()
    assert not checkpoint.exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )
    staging_builder.assert_not_called()
    numerical_builder.assert_not_called()
    runtime_guard.assert_not_called()
    assert (
        _test_git(
            retained.authorization_repository,
            ("show-ref", "--verify", "--hash", G2_ADJOINT_AUTHORIZATION_REF),
        )
        .decode()
        .strip()
        == canonical_id
    )


def test_exact_member_replay_rejects_self_consistently_rehashed_subnormal(
    tmp_path: Path,
) -> None:
    integration = runner.frozen_g2_adjoint_config().integrations[0]
    field = _field(SpectralOperators(integration))
    disposition = G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
    expected: runner.G2AdjointFieldMembers = (("sparse_sine_shear_hat", disposition, field),)
    mutated = field.copy()
    mutated[0, 0, 1, 0] = complex(np.nextafter(0.0, 1.0), -0.5)
    mutated_members: runner.G2AdjointFieldMembers = (
        ("sparse_sine_shear_hat", disposition, mutated),
    )
    archive_path = tmp_path / "mutated.npz"
    evidence = runner.write_canonical_g2_adjoint_archive(
        archive_path,
        "fixtures",
        f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
        mutated_members,
    )
    retained = runner.read_and_verify_g2_adjoint_archive(evidence, archive_path)

    assert runner.require_exact_g2_adjoint_members(expected, expected)
    assert retained[0][2].tobytes(order="C") == mutated.tobytes(order="C")
    with pytest.raises(RuntimeError, match="coefficient bytes"):
        runner.require_exact_g2_adjoint_members(retained, expected)


def test_canonical_archive_rejects_compression_and_comments(tmp_path: Path) -> None:
    config = runner.frozen_g2_adjoint_config().integrations[0]
    field = _field(SpectralOperators(config))
    members: runner.G2AdjointFieldMembers = (
        ("sparse_sine_shear_hat", G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD, field),
    )
    canonical_path = tmp_path / "canonical.npz"
    artifact_path = f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}"
    evidence = runner.write_canonical_g2_adjoint_archive(
        canonical_path,
        "fixtures",
        artifact_path,
        members,
    )
    compressed_path = tmp_path / "compressed.npz"
    with ZipFile(compressed_path, "w", compression=ZIP_DEFLATED) as archive:
        with archive.open("sparse_sine_shear_hat.npy", "w") as member:
            np.save(member, field, allow_pickle=False)
    compressed_evidence = type(evidence).model_validate(
        {
            **evidence.model_dump(),
            "sha256": sha256(compressed_path.read_bytes()).hexdigest(),
        },
        strict=True,
    )
    with pytest.raises(RuntimeError, match="ZIP metadata"):
        runner.read_and_verify_g2_adjoint_archive(compressed_evidence, compressed_path)

    commented_path = tmp_path / "commented.npz"
    commented_path.write_bytes(canonical_path.read_bytes())
    with ZipFile(commented_path, "a") as archive:
        archive.comment = b"mutation"
    commented_evidence = type(evidence).model_validate(
        {
            **evidence.model_dump(),
            "sha256": sha256(commented_path.read_bytes()).hexdigest(),
        },
        strict=True,
    )
    with pytest.raises(RuntimeError, match="ZIP metadata"):
        runner.read_and_verify_g2_adjoint_archive(commented_evidence, commented_path)

    trailing_path = tmp_path / "trailing.npz"
    trailing_path.write_bytes(canonical_path.read_bytes() + b"trailing-junk")
    trailing_evidence = type(evidence).model_validate(
        {
            **evidence.model_dump(),
            "sha256": sha256(trailing_path.read_bytes()).hexdigest(),
        },
        strict=True,
    )
    with pytest.raises(RuntimeError, match="canonical byte representation"):
        runner.read_and_verify_g2_adjoint_archive(trailing_evidence, trailing_path)


def test_attempt_marker_is_strict_durable_and_one_shot(
    tmp_path: Path,
) -> None:
    marker_path = tmp_path / "attempt.json"
    started_at = datetime(2026, 9, 3, tzinfo=UTC)

    marker = runner.create_g2_adjoint_attempt_marker(
        marker_path,
        started_at,
        _process(),
    )

    assert marker.started_at == started_at
    assert marker_path.read_text(encoding="utf-8").endswith("\n")
    with pytest.raises(FileExistsError, match="already exists"):
        runner.create_g2_adjoint_attempt_marker(
            marker_path,
            started_at,
            _process(),
        )
    payload = marker.model_dump()
    payload["run_id"] = "other"
    with pytest.raises(ValidationError):
        type(marker).model_validate(payload, strict=True)


def test_attempt_marker_uses_no_follow_and_file_then_parent_fsync(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    marker_path = tmp_path / "attempt.json"
    open_calls: list[tuple[int, int]] = []
    fsync_kinds: list[Literal["file", "directory"]] = []
    original_open = os.open
    original_fsync = os.fsync

    def recording_open(
        path: str | Path,
        flags: int,
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> int:
        open_calls.append((flags, mode))
        return original_open(path, flags, mode, dir_fd=dir_fd)

    def recording_fsync(descriptor: int) -> None:
        descriptor_mode = os.fstat(descriptor).st_mode
        fsync_kinds.append("directory" if stat.S_ISDIR(descriptor_mode) else "file")
        original_fsync(descriptor)

    monkeypatch.setattr(os, "open", recording_open)
    monkeypatch.setattr(os, "fsync", recording_fsync)

    runner.create_g2_adjoint_attempt_marker(
        marker_path,
        datetime(2026, 9, 3, tzinfo=UTC),
        _process(),
    )

    marker_flags, marker_mode = next(
        (flags, mode) for flags, mode in open_calls if flags & os.O_CREAT
    )
    assert marker_flags & os.O_WRONLY
    assert marker_flags & os.O_CREAT
    assert marker_flags & os.O_EXCL
    assert marker_flags & os.O_NOFOLLOW
    assert marker_flags & os.O_CLOEXEC
    assert all(flags & os.O_NOFOLLOW for flags, _ in open_calls)
    assert all(flags & os.O_CLOEXEC for flags, _ in open_calls)
    assert marker_mode == 0o600
    assert stat.S_IMODE(marker_path.stat().st_mode) == 0o600
    assert fsync_kinds == ["file", "directory"]


@pytest.mark.parametrize("existing_kind", ("partial", "symlink"))
def test_attempt_marker_preserves_preexisting_leaf(
    existing_kind: Literal["partial", "symlink"],
    tmp_path: Path,
) -> None:
    marker_path = tmp_path / "attempt.json"
    target = tmp_path / "target.json"
    target.write_bytes(b"target-bytes")
    if existing_kind == "partial":
        marker_path.write_bytes(b"partial-bytes")
    else:
        marker_path.symlink_to(target)

    with pytest.raises(FileExistsError, match="already exists"):
        runner.create_g2_adjoint_attempt_marker(
            marker_path,
            datetime(2026, 9, 3, tzinfo=UTC),
            _process(),
        )

    if existing_kind == "partial":
        assert marker_path.read_bytes() == b"partial-bytes"
    else:
        assert marker_path.is_symlink()
        assert target.read_bytes() == b"target-bytes"


def test_attempt_marker_survives_parent_fsync_failure(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    marker_path = tmp_path / "attempt.json"
    original_fsync = os.fsync

    def fail_directory_fsync(descriptor: int) -> None:
        if stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise OSError("injected parent fsync failure")
        original_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", fail_directory_fsync)

    with pytest.raises(OSError, match="injected parent fsync failure"):
        runner.create_g2_adjoint_attempt_marker(
            marker_path,
            datetime(2026, 9, 3, tzinfo=UTC),
            _process(),
        )

    assert marker_path.is_file()
    assert marker_path.read_text(encoding="utf-8").endswith("\n")


def test_attempt_marker_survives_strict_reload_failure(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    marker_path = tmp_path / "attempt.json"

    def fail_strict_reload(*_: object, **__: object) -> object:
        raise RuntimeError("injected strict reload failure")

    monkeypatch.setattr(G2AdjointAttemptMarker, "model_validate_json", fail_strict_reload)

    with pytest.raises(RuntimeError, match="injected strict reload failure"):
        runner.create_g2_adjoint_attempt_marker(
            marker_path,
            datetime(2026, 9, 3, tzinfo=UTC),
            _process(),
        )

    assert marker_path.is_file()
    assert marker_path.read_text(encoding="utf-8").endswith("\n")


@pytest.mark.parametrize("symlink_component", ("research", "runs"))
def test_production_marker_never_traverses_symlinked_parent_components(
    symlink_component: Literal["research", "runs"],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    witness = outside / "witness"
    witness.write_bytes(b"preserved\n")
    if symlink_component == "research":
        (outside / "runs").mkdir()
        (repository / "research").symlink_to(outside, target_is_directory=True)
        escaped_marker = outside / "runs" / Path(G2_ADJOINT_ATTEMPT_MARKER_PATH).name
    else:
        (repository / "research").mkdir()
        (repository / "research" / "runs").symlink_to(outside, target_is_directory=True)
        escaped_marker = outside / Path(G2_ADJOINT_ATTEMPT_MARKER_PATH).name
    authorization = Mock(side_effect=AssertionError("authorization reached after parent symlink"))
    staging = Mock(side_effect=AssertionError("staging reached after parent symlink"))
    numerics = Mock(side_effect=AssertionError("science reached after parent symlink"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorization)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(OSError):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert witness.read_bytes() == b"preserved\n"
    assert not escaped_marker.exists()
    assert not escaped_marker.is_symlink()
    authorization.assert_not_called()
    staging.assert_not_called()
    numerics.assert_not_called()


def test_staging_identity_entries_and_cleanup_are_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    staging = runner.create_g2_adjoint_staging_directory()

    assert staging.parent == repository
    assert runner.require_g2_adjoint_staging_directory(staging)
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (staging / name).touch()
    assert runner.require_exact_g2_adjoint_staging_entries(staging, False)
    (staging / "unexpected").touch()
    with pytest.raises(RuntimeError, match="entries"):
        runner.require_exact_g2_adjoint_staging_entries(staging, False)
    (staging / "unexpected").unlink()
    (staging / G2_ADJOINT_CONFIG_FILENAME).unlink()
    (staging / G2_ADJOINT_CONFIG_FILENAME).symlink_to(tmp_path / "missing")
    with pytest.raises(RuntimeError, match="entries"):
        runner.require_exact_g2_adjoint_staging_entries(staging, False)


@pytest.mark.parametrize("path_kind", ("nested", "outside", "file", "bare_prefix"))
def test_staging_rejects_noncanonical_identity(
    path_kind: Literal["nested", "outside", "file", "bare_prefix"],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    if path_kind == "nested":
        staging = repository / "nested" / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
        staging.mkdir(parents=True)
    elif path_kind == "outside":
        staging = tmp_path / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
        staging.mkdir()
    elif path_kind == "file":
        staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
        staging.touch()
    else:
        staging = repository / G2_ADJOINT_STAGING_DIRECTORY_PREFIX
        staging.mkdir()

    with pytest.raises(RuntimeError, match="identity or containment"):
        runner.require_g2_adjoint_staging_directory(staging)


def test_staging_cleanup_never_follows_substituted_symlink(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    witness = outside / "witness"
    witness.write_bytes(b"preserved")
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
    staging.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    with pytest.raises(RuntimeError, match="identity or containment"):
        runner.cleanup_g2_adjoint_staging_directory(staging)

    assert staging.is_symlink()
    assert witness.read_bytes() == b"preserved"


def test_compiled_final_literals_still_require_external_ref_before_side_effects(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "missing-authorization-ref-repository"
    shutil.copytree(retained.authorization_repository, repository)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.unlink()
    shutil.rmtree(repository / retained.checkpoint.name)
    _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
    runtime_guard = Mock(side_effect=AssertionError("runtime reached before authorization"))
    marker_writer = Mock(side_effect=AssertionError("marker reached before authorization"))
    numerical_builder = Mock(side_effect=AssertionError("numerics reached before authorization"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", runtime_guard)
    monkeypatch.setattr(runner, "create_g2_adjoint_attempt_marker", marker_writer)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)

    with pytest.raises(RuntimeError, match="v2 production authorization ref is not installed"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))
    monkeypatch.setattr(runner.logger, "exception", lambda *_: None)
    assert runner.main(("--output-directory", G2_ADJOINT_CHECKPOINT_DIRECTORY)) == 2
    assert not marker.exists()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )
    runtime_guard.assert_not_called()
    marker_writer.assert_not_called()
    numerical_builder.assert_not_called()


def test_production_cli_requires_one_explicit_mode() -> None:
    with pytest.raises(SystemExit) as rejection:
        runner.parse_g2_adjoint_cli_arguments(())

    assert rejection.value.code == 2


def test_noncanonical_output_is_rejected_lexically_before_ref_or_marker(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    ref_gate = Mock(side_effect=AssertionError("ref gate reached after lexical output drift"))
    marker_writer = Mock(side_effect=AssertionError("marker reached after lexical output drift"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", ref_gate)
    monkeypatch.setattr(runner, "create_g2_adjoint_attempt_marker", marker_writer)

    with pytest.raises(RuntimeError, match="output argument is not the exact canonical path"):
        runner.run_g2_adjoint_manifold(repository / G2_ADJOINT_CHECKPOINT_DIRECTORY)

    ref_gate.assert_not_called()
    marker_writer.assert_not_called()


@pytest.mark.parametrize("ref_kind", ("broken", "dangling"))
def test_any_physical_loose_v2_ref_forces_marker_before_authorization_rejection(
    ref_kind: Literal["broken", "dangling"],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / f"physical-{ref_kind}-ref-repository"
    shutil.copytree(retained.authorization_repository, repository, copy_function=os.link)
    shutil.rmtree(repository / retained.checkpoint.name)
    (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).unlink()
    common_directory = Path(
        _test_git(repository, ("rev-parse", "--path-format=absolute", "--git-common-dir"))
        .decode()
        .strip()
    )
    loose_ref = common_directory.joinpath(*Path(G2_ADJOINT_AUTHORIZATION_REF).parts)
    _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
    loose_ref.parent.mkdir(parents=True, exist_ok=True)
    if ref_kind == "broken":
        loose_ref.write_text("not-a-git-object\n", encoding="ascii")
    else:
        loose_ref.symlink_to(common_directory / "absent-v2-ref")
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        retained.final_literal_authority,
    )
    monkeypatch.chdir(repository)
    numerical_builder = Mock(side_effect=AssertionError("science reached after invalid ref"))
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerical_builder)

    with pytest.raises(RuntimeError, match="raw Git observation failed"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    assert marker.is_file()
    assert not marker.is_symlink()
    numerical_builder.assert_not_called()


def test_packed_v2_authorization_ref_is_physically_eligible(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "packed-ref-repository"
    shutil.copytree(retained.authorization_repository, repository, copy_function=os.link)
    _test_git(repository, ("pack-refs", "--all", "--prune"))
    common_directory = Path(
        _test_git(repository, ("rev-parse", "--path-format=absolute", "--git-common-dir"))
        .decode()
        .strip()
    )
    loose_ref = common_directory.joinpath(*Path(G2_ADJOINT_AUTHORIZATION_REF).parts)

    assert not loose_ref.exists()
    assert (
        G2_ADJOINT_AUTHORIZATION_REF.encode("ascii")
        in (common_directory / "packed-refs").read_bytes()
    )
    assert runner.require_g2_adjoint_authorization_ref_installed(repository)


def test_malformed_packed_v2_ref_still_forces_marker_before_git_validation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "malformed-packed-ref-repository"
    (repository / "research" / "runs").mkdir(parents=True)
    _test_git(repository, ("init", "--quiet"))
    malformed_record = (
        b"malformed-object-token " + G2_ADJOINT_AUTHORIZATION_REF.encode("ascii") + b"\n"
    )
    (repository / ".git" / "packed-refs").write_bytes(malformed_record)
    object_token, ref_name = malformed_record.rstrip(b"\n").split(b" ", maxsplit=1)
    assert len(object_token) != 40
    assert ref_name == G2_ADJOINT_AUTHORIZATION_REF.encode("ascii")
    staging = Mock(side_effect=AssertionError("staging reached after malformed packed ref"))
    numerics = Mock(side_effect=AssertionError("science reached after malformed packed ref"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="authorization requires detached HEAD"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    staging.assert_not_called()
    numerics.assert_not_called()


@pytest.mark.parametrize(
    "packed_record",
    (
        b"# refs/tags/g2-adjoint-manifold-v2-production-authorization\n",
        b"^malformed refs/tags/g2-adjoint-manifold-v2-production-authorization\n",
    ),
)
def test_packed_ref_comment_or_peeled_continuation_does_not_authorize_marker(
    packed_record: bytes,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "non-record-packed-ref-repository"
    (repository / "research" / "runs").mkdir(parents=True)
    _test_git(repository, ("init", "--quiet"))
    (repository / ".git" / "packed-refs").write_bytes(packed_record)
    marker_writer = Mock(side_effect=AssertionError("marker reached without physical ref"))
    numerics = Mock(side_effect=AssertionError("science reached without physical ref"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "create_g2_adjoint_attempt_marker", marker_writer)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="v2 production authorization ref is not installed"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert packed_record.rstrip(b"\n").endswith(G2_ADJOINT_AUTHORIZATION_REF.encode("ascii"))
    assert not (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).exists()
    marker_writer.assert_not_called()
    numerics.assert_not_called()


def test_physical_v2_ref_forces_marker_before_injected_git_environment_rejection(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "injected-git-environment-repository"
    _copy_authorized_repository_without_v2_artifacts(retained, repository)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    numerics = Mock(side_effect=AssertionError("science reached after injected Git environment"))
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="injected Git environment"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    numerics.assert_not_called()


@pytest.mark.parametrize(
    ("target", "path_kind"),
    (
        ("output", "directory"),
        ("output", "file"),
        ("output", "dangling_symlink"),
        ("staging", "directory"),
        ("staging", "file"),
        ("staging", "dangling_symlink"),
    ),
)
def test_preexisting_output_or_staging_is_rejected_after_marker_and_preserved(
    target: Literal["output", "staging"],
    path_kind: Literal["directory", "file", "dangling_symlink"],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    (repository / "research" / "runs").mkdir(parents=True)
    hostile = (
        repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
        if target == "output"
        else repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}hostile"
    )
    if path_kind == "directory":
        hostile.mkdir()
    elif path_kind == "file":
        hostile.write_bytes(b"hostile\n")
    else:
        hostile.symlink_to(repository / "absent-hostile-target")
    authorization = Mock(side_effect=AssertionError("authorization reached after hostile path"))
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorization)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", lambda: _process(repository))

    with pytest.raises(FileExistsError):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert hostile.exists() or hostile.is_symlink()
    authorization.assert_not_called()


def test_hostile_runtime_is_recorded_before_exact_invocation_rejection(
    authorization_evidence: G2AdjointAuthorizationEvidence,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    (repository / "research" / "runs").mkdir(parents=True)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda *_: authorization_evidence,
    )
    monkeypatch.delenv("UV", raising=False)
    numerics = Mock(side_effect=AssertionError("science reached after runtime drift"))
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)

    with pytest.raises(RuntimeError, match="production invocation is not frozen"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    marker = G2AdjointAttemptMarker.model_validate_json(
        (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).read_bytes(),
        strict=True,
    )
    assert next(item.value for item in marker.environment if item.name == "UV") is None
    numerics.assert_not_called()


def test_exact_elected_launcher_is_hard_disabled_without_side_effects() -> None:
    repository = Path(G2_ADJOINT_PRODUCTION_ROOT)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    checkpoint = repository / G2_ADJOINT_CHECKPOINT_DIRECTORY
    pycache = Path(G2_ADJOINT_PYCACHE_PREFIX)
    staging_before = tuple(
        item.name
        for item in repository.iterdir()
        if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
    )
    refs_before = subprocess.run(
        ("git", "show-ref"),
        cwd=repository,
        check=False,
        capture_output=True,
    ).stdout
    objects_before = subprocess.run(
        ("git", "count-objects", "-v"),
        cwd=repository,
        check=True,
        capture_output=True,
    ).stdout
    assert not marker.exists()
    assert not checkpoint.exists()
    assert not pycache.exists()

    completed = subprocess.run(
        tuple(shlex.split(G2_ADJOINT_PRODUCTION_COMMAND)),
        cwd=repository,
        check=False,
        capture_output=True,
    )

    assert completed.returncode == 2
    assert not marker.exists()
    assert not checkpoint.exists()
    assert not pycache.exists()
    assert (
        tuple(
            item.name
            for item in repository.iterdir()
            if item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
        )
        == staging_before
    )
    assert (
        subprocess.run(
            ("git", "show-ref"),
            cwd=repository,
            check=False,
            capture_output=True,
        ).stdout
        == refs_before
    )
    assert (
        subprocess.run(
            ("git", "count-objects", "-v"),
            cwd=repository,
            check=True,
            capture_output=True,
        ).stdout
        == objects_before
    )


def test_transaction_preserves_marker_when_preflight_fails(
    authorization_evidence: G2AdjointAuthorizationEvidence,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    runs = repository / "research" / "runs"
    runs.mkdir(parents=True)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda _request: authorization_evidence,
    )
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", lambda *_: True)

    def fail_preflight(_: tuple[str, ...]) -> None:
        raise RuntimeError("injected preflight failure")

    monkeypatch.setattr(runner, "capture_g2_adjoint_source_snapshot", fail_preflight)

    with pytest.raises(RuntimeError, match="injected preflight failure"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    assert marker.is_file()
    assert G2AdjointAttemptMarker.model_validate_json(
        marker.read_bytes(),
        strict=True,
    )
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )


def test_transaction_cleans_only_validated_staging_after_numerical_failure(
    authorization_evidence: G2AdjointAuthorizationEvidence,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    runs = repository / "research" / "runs"
    runs.mkdir(parents=True)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda _request: authorization_evidence,
    )
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", _process)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", lambda *_: True)
    snapshot = object()
    monkeypatch.setattr(runner, "capture_g2_adjoint_source_snapshot", lambda *_: snapshot)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "load_and_verify_gate8a_fixture_dependency",
        lambda *_: (object(), ()),
    )

    def fail_numerics(_: object) -> None:
        raise RuntimeError("injected numerical infrastructure failure")

    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", fail_numerics)

    with pytest.raises(RuntimeError, match="injected numerical infrastructure failure"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )


def test_real_authorization_ref_deletion_after_marker_is_caught_before_sealing(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    retained = retained_replay_checkpoint
    repository = tmp_path / "lifecycle-repository"
    authorization, final_literal_authority = _authorization_repository(
        repository,
        retained.graph,
        retained.report.payload.evidence,
        retained.report.payload.ledger,
    )
    source_guard_calls = 0
    original_source_guard = runner.require_unchanged_g2_adjoint_source_state
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(
        runner,
        "G2_ADJOINT_FINAL_LITERAL_AUTHORITY",
        final_literal_authority,
    )
    monkeypatch.chdir(repository)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda _request: authorization,
    )
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", lambda: _process(repository))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "load_and_verify_gate8a_fixture_dependency",
        lambda *_: (
            retained.report.payload.gate8a_fixture_dependency,
            retained.graph.gate8a_fixtures,
        ),
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", lambda *_: retained.graph)
    computation = Mock()
    computation.evidence = retained.report.payload.evidence
    computation.wall_times = ()
    monkeypatch.setattr(runner, "build_g2_adjoint_scientific_computation", lambda *_: computation)
    monkeypatch.setattr(
        runner,
        "build_g2_adjoint_verdict",
        lambda *_: retained.report.payload.verdict,
    )
    monkeypatch.setattr(
        runner,
        "build_g2_adjoint_ledger",
        lambda *_: retained.report.payload.ledger,
    )

    def write_archive(
        path: Path,
        role: Literal["fixtures", "results"],
        _artifact_path: str,
        _members: runner.G2AdjointFieldMembers,
    ) -> object:
        path.write_bytes(role.encode("ascii"))
        return retained.report.payload.archives[0 if role == "fixtures" else 1]

    monkeypatch.setattr(runner, "write_canonical_g2_adjoint_archive", write_archive)
    monkeypatch.setattr(runner, "read_and_verify_g2_adjoint_archive", lambda *_: ())

    def source_guard(
        recorded: G2AdjointSourceSnapshot,
        current: G2AdjointSourceSnapshot,
        owned_paths: tuple[str, ...],
    ) -> GatePassedFlag:
        nonlocal source_guard_calls
        original_source_guard(recorded, current, owned_paths)
        source_guard_calls += 1
        if source_guard_calls == 2:
            _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
        return True

    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", source_guard)

    with pytest.raises(RuntimeError, match="raw Git observation failed"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert source_guard_calls == 2
    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )


def test_top_level_transaction_cleans_owned_staging_after_late_seal_failure(
    authorization_evidence: G2AdjointAuthorizationEvidence,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    (repository / "research" / "runs").mkdir(parents=True)
    graph = Mock()
    graph.fixture_members = ()
    graph.result_members = ()
    computation = Mock()
    computation.evidence = object()
    computation.wall_times = ()
    verdict = Mock()
    verdict.passed = True
    snapshot = Mock()
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda _request: authorization_evidence,
    )
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", lambda: _process(repository))
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", lambda *_: True)
    monkeypatch.setattr(runner, "capture_g2_adjoint_source_snapshot", lambda *_: snapshot)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "load_and_verify_gate8a_fixture_dependency",
        lambda *_: (object(), ()),
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", lambda *_: graph)
    monkeypatch.setattr(runner, "build_g2_adjoint_scientific_computation", lambda *_: computation)
    monkeypatch.setattr(runner, "build_g2_adjoint_verdict", lambda *_: verdict)
    monkeypatch.setattr(
        runner,
        "build_g2_adjoint_ledger",
        lambda *_: _ledger(G2AdjointRunStatus.PASSED),
    )
    monkeypatch.setattr(runner, "_require_authorized_g2_adjoint_output_graph", lambda *_: True)

    def write_archive(
        path: Path,
        role: Literal["fixtures", "results"],
        _artifact_path: str,
        _members: object,
    ) -> object:
        path.write_bytes(role.encode("ascii"))
        return object()

    monkeypatch.setattr(runner, "write_canonical_g2_adjoint_archive", write_archive)
    monkeypatch.setattr(runner, "read_and_verify_g2_adjoint_archive", lambda *_: ())
    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        lambda *_: authorization_evidence,
    )
    monkeypatch.setattr(runner, "g2_adjoint_trajectory_digests", lambda *_: ())
    monkeypatch.setattr(runner, "_ReportAssembly", lambda **_: object())

    def fail_seal(*_: object) -> None:
        raise RuntimeError("injected late seal failure")

    monkeypatch.setattr(runner, "seal_and_publish_g2_adjoint_checkpoint", fail_seal)

    with pytest.raises(RuntimeError, match="injected late seal failure"):
        runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert (repository / G2_ADJOINT_ATTEMPT_MARKER_PATH).is_file()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not any(
        item.name.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX) for item in repository.iterdir()
    )


def test_authorized_transaction_orders_preflight_numerics_supports_and_seal(
    authorization_evidence: G2AdjointAuthorizationEvidence,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    runs = repository / "research" / "runs"
    runs.mkdir(parents=True)
    events: list[str] = []
    authorization_requests: list[runner._G2AdjointProductionObservationRequest] = []
    graph = Mock()
    graph.fixture_members = (("fixture_hat", object(), object()),)
    graph.result_members = (("result_hat", object(), object()),)
    computation = Mock()
    computation.evidence = object()
    computation.wall_times = ()
    verdict = Mock()
    verdict.passed = True
    ledger = _ledger(G2AdjointRunStatus.PASSED)
    report = Mock()
    report.status = G2AdjointRunStatus.PASSED
    snapshot = Mock()
    original_marker = runner.create_g2_adjoint_attempt_marker
    original_staging = runner.create_g2_adjoint_staging_directory
    original_write_text = runner._write_text_file
    original_artifacts = runner.build_g2_adjoint_support_artifacts
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    def authorization_ref(*_: object) -> GatePassedFlag:
        events.append("authorization_ref")
        return True

    def authorize(
        request: runner._G2AdjointProductionObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        events.append("authorization")
        authorization_requests.append(request)
        return authorization_evidence

    def process() -> G2AdjointProcessEvidence:
        events.append("process")
        return _process()

    def invocation(*_: object) -> GatePassedFlag:
        events.append("invocation")
        return True

    def canonical_parents(*_: object) -> GatePassedFlag:
        events.append("canonical_parents")
        return True

    def marker(*arguments: object) -> G2AdjointAttemptMarker:
        events.append("marker")
        return original_marker(*arguments)  # type: ignore[arg-type]

    def capture(*_: object) -> object:
        events.append("snapshot")
        return snapshot

    def source_locks(*_: object) -> GatePassedFlag:
        events.append("source_locks")
        return True

    def staging() -> Path:
        events.append("staging")
        return original_staging()

    def gate8a_dependency(*_: object) -> tuple[object, tuple[object, ...]]:
        events.append("gate8a_dependency")
        return object(), ()

    def numerics(*_: object) -> object:
        events.append("numerics")
        return graph

    def science(*_: object) -> object:
        events.append("science")
        return computation

    def build_verdict(*_: object) -> object:
        events.append("verdict")
        return verdict

    def build_ledger(*_: object) -> G2AdjointLedgerDocument:
        events.append("ledger")
        return ledger

    def output_graph(*_: object) -> GatePassedFlag:
        events.append("output_graph")
        return True

    def unchanged_source(*_: object) -> GatePassedFlag:
        events.append("unchanged_source")
        return True

    def write_text(path: Path, content: str) -> None:
        events.append(f"write:{path.name}")
        original_write_text(path, content)

    def write_archive(
        path: Path,
        role: Literal["fixtures", "results"],
        _artifact_path: str,
        _members: object,
    ) -> object:
        events.append(f"write:{role}")
        path.write_bytes(role.encode("utf-8"))
        return object()

    def read_archive(*_: object) -> tuple[object, ...]:
        events.append("read_archive")
        return ()

    def artifacts(staging_path: Path, marker_path: Path) -> object:
        events.append("artifacts")
        return original_artifacts(staging_path, marker_path)

    def external_authorization(*_: object) -> G2AdjointAuthorizationEvidence:
        events.append("external_authorization")
        return authorization_evidence

    def assemble(**_: object) -> object:
        events.append("assemble")
        return object()

    def seal(*_: object) -> object:
        events.append("seal")
        return report

    monkeypatch.setattr(runner, "require_g2_adjoint_authorization_ref_installed", authorization_ref)
    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorize)
    monkeypatch.setattr(runner, "observed_g2_adjoint_process", process)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_invocation", invocation)
    monkeypatch.setattr(runner, "require_g2_adjoint_canonical_path_parents", canonical_parents)
    monkeypatch.setattr(runner, "create_g2_adjoint_attempt_marker", marker)
    monkeypatch.setattr(runner, "capture_g2_adjoint_source_snapshot", capture)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", source_locks)
    monkeypatch.setattr(runner, "create_g2_adjoint_staging_directory", staging)
    monkeypatch.setattr(runner, "load_and_verify_gate8a_fixture_dependency", gate8a_dependency)
    monkeypatch.setattr(runner, "build_g2_adjoint_numerical_graph", numerics)
    monkeypatch.setattr(runner, "build_g2_adjoint_scientific_computation", science)
    monkeypatch.setattr(runner, "build_g2_adjoint_verdict", build_verdict)
    monkeypatch.setattr(runner, "build_g2_adjoint_ledger", build_ledger)
    monkeypatch.setattr(runner, "_require_authorized_g2_adjoint_output_graph", output_graph)
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", unchanged_source)
    monkeypatch.setattr(runner, "_write_text_file", write_text)
    monkeypatch.setattr(runner, "write_canonical_g2_adjoint_archive", write_archive)
    monkeypatch.setattr(runner, "read_and_verify_g2_adjoint_archive", read_archive)
    monkeypatch.setattr(runner, "build_g2_adjoint_support_artifacts", artifacts)
    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        external_authorization,
    )
    monkeypatch.setattr(runner, "g2_adjoint_trajectory_digests", lambda *_: ())
    monkeypatch.setattr(runner, "_ReportAssembly", assemble)
    monkeypatch.setattr(runner, "seal_and_publish_g2_adjoint_checkpoint", seal)

    actual = runner.run_g2_adjoint_manifold(Path(G2_ADJOINT_CHECKPOINT_DIRECTORY))

    assert actual is report
    assert authorization_requests == [
        runner._G2AdjointProductionObservationRequest(
            repository_root=repository,
            output_directory=Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            owned_paths=(G2_ADJOINT_ATTEMPT_MARKER_PATH,),
        )
    ]
    assert events == [
        "authorization_ref",
        "process",
        "marker",
        "canonical_parents",
        "authorization",
        "invocation",
        "snapshot",
        "source_locks",
        "staging",
        "gate8a_dependency",
        "numerics",
        "science",
        "verdict",
        "ledger",
        "output_graph",
        "snapshot",
        "unchanged_source",
        f"write:{G2_ADJOINT_CONFIG_FILENAME}",
        "write:fixtures",
        "write:results",
        "read_archive",
        "read_archive",
        f"write:{G2_ADJOINT_LEDGER_FILENAME}",
        "artifacts",
        "snapshot",
        "unchanged_source",
        "external_authorization",
        "assemble",
        "seal",
    ]


def test_publication_requires_live_guard_and_refuses_existing_destination(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    artifact_parent = repository / "research" / "runs"
    artifact_parent.mkdir(parents=True)
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
    staging.mkdir()
    destination = Path(G2_ADJOINT_CHECKPOINT_DIRECTORY)
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    report = retained_replay_checkpoint.report
    authorization = retained_replay_checkpoint.authorization
    authorization_requests: list[runner._G2AdjointProductionObservationRequest] = []
    report_sha256: Sha256Digest = "0" * 64
    request = runner._G2AdjointPublicationRequest(
        staging_directory=staging,
        output_directory=destination,
        report=report,
        marker_path=marker,
        report_sha256=report_sha256,
        authorization=authorization,
    )

    assert not hasattr(runner, "publish_g2_checkpoint")
    assert not hasattr(runner, "publish_g2_adjoint_checkpoint")
    with pytest.raises(RuntimeError, match="raw Git observation failed"):
        runner._publish_g2_adjoint_checkpoint(request)
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    def authorize_publication(
        observation_request: runner._G2AdjointProductionObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        authorization_requests.append(observation_request)
        return authorization

    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        authorize_publication,
    )
    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        lambda *_: authorization,
    )
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_REPORT_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (staging / name).touch()
    (repository / destination).mkdir()
    monkeypatch.setattr(
        runner,
        "require_unchanged_g2_adjoint_staged_bytes",
        lambda *_: True,
    )
    with pytest.raises(FileExistsError):
        runner._publish_g2_adjoint_checkpoint(request)
    assert authorization_requests == [
        runner._G2AdjointProductionObservationRequest(
            repository_root=repository,
            output_directory=destination,
            owned_paths=(
                G2_ADJOINT_ATTEMPT_MARKER_PATH,
                staging.name,
                G2_ADJOINT_CHECKPOINT_DIRECTORY,
            ),
        )
    ]


@pytest.mark.parametrize("mutated_artifact", ("config", "report"))
def test_seal_rehashes_staged_bytes_after_replay_before_publish(
    mutated_artifact: Literal["config", "report"],
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    (repository / "research" / "runs").mkdir(parents=True)
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
    staging.mkdir()
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.write_bytes(b"marker")
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (staging / name).write_bytes(name.encode("utf-8"))
    report = _report_for_staging(retained_replay_checkpoint.report, staging, marker)
    final_snapshot = report.payload.provenance.final_snapshot
    assembly = Mock()
    assembly.staging = staging.name
    assembly.final_snapshot = final_snapshot
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(
        runner,
        "require_g2_adjoint_production_authorization",
        lambda _request: retained_replay_checkpoint.authorization,
    )
    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        lambda *_: retained_replay_checkpoint.authorization,
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_report", lambda *_: report)
    monkeypatch.setattr(
        G2AdjointReport,
        "model_validate_json",
        lambda *_args, **_kwargs: report,
    )

    def mutate_after_replay(*_: object) -> object:
        path = (
            staging / G2_ADJOINT_CONFIG_FILENAME
            if mutated_artifact == "config"
            else staging / G2_ADJOINT_REPORT_FILENAME
        )
        path.write_bytes(path.read_bytes() + b"mutation")
        return report

    monkeypatch.setattr(runner, "replay_g2_adjoint_report", mutate_after_replay)
    monkeypatch.setattr(
        runner,
        "capture_g2_adjoint_source_snapshot",
        lambda *_: final_snapshot,
    )
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", lambda *_: True)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "_publish_g2_checkpoint",
        lambda *_: pytest.fail("publication reached after a staged-byte mutation"),
    )

    with pytest.raises(RuntimeError, match=r"staged .* bytes changed"):
        runner.seal_and_publish_g2_adjoint_checkpoint(
            cast(runner._ReportAssembly, assembly),
            marker,
            Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            retained_replay_checkpoint.authorization,
        )


def test_seal_rechecks_authorization_and_bytes_immediately_before_publish(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    runs = repository / "research" / "runs"
    runs.mkdir(parents=True)
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
    staging.mkdir()
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.write_bytes(b"marker")
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (staging / name).write_bytes(name.encode("utf-8"))
    events: list[str] = []
    authorization_requests: list[runner._G2AdjointProductionObservationRequest] = []
    report = _report_for_staging(retained_replay_checkpoint.report, staging, marker)
    final_snapshot = report.payload.provenance.final_snapshot
    assembly = Mock()
    assembly.staging = staging.name
    assembly.final_snapshot = final_snapshot
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    def authorize(
        request: runner._G2AdjointProductionObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        events.append("authorization")
        authorization_requests.append(request)
        return retained_replay_checkpoint.authorization

    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorize)

    def observe_authorization(
        _request: runner._G2AdjointAuthorizationObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        events.append("external_authorization")
        return retained_replay_checkpoint.authorization

    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        observe_authorization,
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_report", lambda *_: report)
    monkeypatch.setattr(
        G2AdjointReport,
        "model_validate_json",
        lambda *_args, **_kwargs: report,
    )

    def replay(*_: object) -> object:
        events.append("replay")
        return report

    def capture_live_source(*_: object) -> object:
        events.append("live_source")
        return final_snapshot

    def guard_source(*_: object) -> GatePassedFlag:
        events.append("source_guard")
        return True

    def guard_runtime() -> GatePassedFlag:
        events.append("runtime_guard")
        return True

    monkeypatch.setattr(runner, "replay_g2_adjoint_report", replay)
    monkeypatch.setattr(runner, "capture_g2_adjoint_source_snapshot", capture_live_source)
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", guard_source)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(
        runner,
        "require_frozen_g2_adjoint_runtime_environment",
        guard_runtime,
    )
    original_byte_guard = runner.require_unchanged_g2_adjoint_staged_bytes

    def check_bytes(
        checked_report: G2AdjointReport,
        checked_staging: Path,
        checked_marker: Path,
        checked_digest: Sha256Digest,
    ) -> GatePassedFlag:
        events.append("byte_guard")
        return original_byte_guard(
            checked_report,
            checked_staging,
            checked_marker,
            checked_digest,
        )

    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_staged_bytes", check_bytes)
    monkeypatch.setattr(
        runner,
        "_publish_g2_checkpoint",
        lambda *_: events.append("atomic_publish"),
    )

    sealed = runner.seal_and_publish_g2_adjoint_checkpoint(
        cast(runner._ReportAssembly, assembly),
        marker,
        Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
        retained_replay_checkpoint.authorization,
    )

    assert sealed is report
    expected_request = runner._G2AdjointProductionObservationRequest(
        repository_root=repository,
        output_directory=Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
        owned_paths=(
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
            staging.name,
            G2_ADJOINT_CHECKPOINT_DIRECTORY,
        ),
    )
    assert authorization_requests == [expected_request, expected_request]
    assert events == [
        "authorization",
        "replay",
        "live_source",
        "source_guard",
        "runtime_guard",
        "authorization",
        "external_authorization",
        "byte_guard",
        "atomic_publish",
    ]


@pytest.mark.parametrize(
    ("mutation_seam", "expected_error"),
    (
        ("after_replay", "raw Git observation failed"),
        ("before_private_publish", "authorization manifest differs from final literals"),
    ),
)
def test_real_authorization_drift_is_caught_at_late_sealing_boundaries(
    mutation_seam: Literal["after_replay", "before_private_publish"],
    expected_error: str,
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    retained = retained_replay_checkpoint
    repository = retained.authorization_repository
    staging = retained.checkpoint
    marker = retained.marker_path
    report_path = staging / G2_ADJOINT_REPORT_FILENAME
    report_bytes = report_path.read_bytes()
    canonical_id = retained.authorization.observation.tag_object_id
    moved_ref = "refs/tags/g2-adjoint-hostile-lifecycle-move"
    drifted_id = _valid_drifted_authorization_tag(repository, retained.authorization)
    assembly = Mock()
    assembly.staging = staging.name
    assembly.final_snapshot = retained.report.payload.provenance.final_snapshot
    authorization_calls = 0
    original_replay = runner.replay_g2_adjoint_report
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)
    monkeypatch.chdir(repository)

    def authorize(
        _request: runner._G2AdjointProductionObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        nonlocal authorization_calls
        authorization_calls += 1
        if mutation_seam == "before_private_publish" and authorization_calls == 2:
            _set_authorization_ref(repository, drifted_id)
        return retained.authorization

    def replay(*arguments: object) -> G2AdjointReport:
        replayed = (
            original_replay(*cast(tuple[Path, Path], arguments))
            if mutation_seam == "after_replay"
            else retained.report
        )
        if mutation_seam == "after_replay":
            _test_git(repository, ("update-ref", moved_ref, canonical_id))
            _test_git(repository, ("update-ref", "-d", G2_ADJOINT_AUTHORIZATION_REF))
        return replayed

    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorize)
    monkeypatch.setattr(runner, "build_g2_adjoint_report", lambda *_: retained.report)
    monkeypatch.setattr(runner, "replay_g2_adjoint_report", replay)
    monkeypatch.setattr(
        runner,
        "capture_g2_adjoint_source_snapshot",
        lambda *_: retained.report.payload.provenance.final_snapshot,
    )
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", lambda *_: True)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "_publish_g2_checkpoint",
        lambda *_: pytest.fail("atomic publication reached after authorization drift"),
    )
    report_path.unlink()
    try:
        with pytest.raises(RuntimeError, match=expected_error):
            runner.seal_and_publish_g2_adjoint_checkpoint(
                cast(runner._ReportAssembly, assembly),
                marker,
                Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
                retained.authorization,
            )
    finally:
        _test_git(repository, ("update-ref", "-d", moved_ref))
        _set_authorization_ref(repository, canonical_id)
        report_path.write_bytes(report_bytes)

    assert authorization_calls == 2
    assert marker.is_file()
    assert staging.is_dir()
    assert not (repository / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()


def test_final_authorization_mutation_is_rehashed_before_atomic_publish(
    retained_replay_checkpoint: _RetainedReplayCheckpoint,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    (repository / "research" / "runs").mkdir(parents=True)
    staging = repository / f"{G2_ADJOINT_STAGING_DIRECTORY_PREFIX}test"
    staging.mkdir()
    marker = repository / G2_ADJOINT_ATTEMPT_MARKER_PATH
    marker.write_bytes(b"marker")
    for name in (
        G2_ADJOINT_CONFIG_FILENAME,
        G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
        G2_ADJOINT_LEDGER_FILENAME,
        G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
    ):
        (staging / name).write_bytes(name.encode("utf-8"))
    report = _report_for_staging(retained_replay_checkpoint.report, staging, marker)
    final_snapshot = report.payload.provenance.final_snapshot
    assembly = Mock()
    assembly.staging = staging.name
    assembly.final_snapshot = final_snapshot
    authorization_calls = 0
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    def authorize(
        _request: runner._G2AdjointProductionObservationRequest,
    ) -> G2AdjointAuthorizationEvidence:
        nonlocal authorization_calls
        authorization_calls += 1
        if authorization_calls == 2:
            config_path = staging / G2_ADJOINT_CONFIG_FILENAME
            config_path.write_bytes(config_path.read_bytes() + b"mutation")
        return retained_replay_checkpoint.authorization

    monkeypatch.setattr(runner, "require_g2_adjoint_production_authorization", authorize)
    monkeypatch.setattr(
        runner,
        "observe_g2_adjoint_external_authorization",
        lambda *_: retained_replay_checkpoint.authorization,
    )
    monkeypatch.setattr(runner, "build_g2_adjoint_report", lambda *_: report)
    monkeypatch.setattr(
        G2AdjointReport,
        "model_validate_json",
        lambda *_args, **_kwargs: report,
    )
    monkeypatch.setattr(runner, "replay_g2_adjoint_report", lambda *_: report)
    monkeypatch.setattr(
        runner,
        "capture_g2_adjoint_source_snapshot",
        lambda *_: final_snapshot,
    )
    monkeypatch.setattr(runner, "require_unchanged_g2_adjoint_source_state", lambda *_: True)
    monkeypatch.setattr(runner, "require_g2_adjoint_source_locks", lambda *_: True)
    monkeypatch.setattr(runner, "require_frozen_g2_adjoint_runtime_environment", lambda: True)
    monkeypatch.setattr(
        runner,
        "_publish_g2_checkpoint",
        lambda *_: pytest.fail("atomic publication reached after final mutation"),
    )

    with pytest.raises(RuntimeError, match="staged support bytes changed"):
        runner.seal_and_publish_g2_adjoint_checkpoint(
            cast(runner._ReportAssembly, assembly),
            marker,
            Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            retained_replay_checkpoint.authorization,
        )

    assert authorization_calls == 2


def test_runner_import_captures_numpy_preimport_state_in_fresh_process(tmp_path: Path) -> None:
    cache_prefix = tmp_path / "absent-pycache"
    environment = os.environ.copy()
    for name, value in (
        ("OPENBLAS_NUM_THREADS", "1"),
        ("OMP_NUM_THREADS", "1"),
        ("MKL_NUM_THREADS", "1"),
        ("NUMEXPR_NUM_THREADS", "1"),
        ("PYTHONDONTWRITEBYTECODE", "1"),
        ("PYTHONPYCACHEPREFIX", str(cache_prefix)),
    ):
        environment[name] = value
    command = (
        sys.executable,
        "-c",
        "from ns_persistence.experiments import g2_adjoint_manifold as r; "
        "assert r.NUMPY_IMPORTED_BEFORE_PACKAGE is False; "
        "assert r.NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY == ('1','1','1','1')",
    )

    completed = subprocess.run(
        command,
        cwd=runner.PROJECT_ROOT,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    assert not cache_prefix.exists()


def test_runtime_guard_rejects_numpy_preimport_and_existing_cache(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for name in runner.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(name, "1")
    monkeypatch.setenv("VIRTUAL_ENV", G2_ADJOINT_VIRTUAL_ENV)
    monkeypatch.setenv("UV_CACHE_DIR", G2_ADJOINT_UV_CACHE_DIRECTORY)
    monkeypatch.setenv("UV", G2_ADJOINT_UV_EXECUTABLE)
    monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", G2_ADJOINT_UV_RUN_RECURSION_DEPTH)
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setenv("PYTHONPYCACHEPREFIX", G2_ADJOINT_PYCACHE_PREFIX)
    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        ("1", "1", "1", "1"),
    )
    absent_cache = tmp_path / "absent-cache"
    monkeypatch.setattr(runner, "PYCACHE_PREFIX", absent_cache)

    assert runner.require_frozen_g2_adjoint_runtime_environment()

    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", True)
    with pytest.raises(RuntimeError, match="runtime environment"):
        runner.require_frozen_g2_adjoint_runtime_environment()
    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    absent_cache.mkdir()
    with pytest.raises(RuntimeError, match="runtime environment"):
        runner.require_frozen_g2_adjoint_runtime_environment()
    cache_symlink = tmp_path / "cache-symlink"
    cache_symlink.symlink_to(tmp_path / "missing-cache", target_is_directory=True)
    monkeypatch.setattr(runner, "PYCACHE_PREFIX", cache_symlink)
    with pytest.raises(RuntimeError, match="runtime environment"):
        runner.require_frozen_g2_adjoint_runtime_environment()


@pytest.mark.parametrize(
    ("observation_kind", "expected_value"),
    (
        ("absent", None),
        ("empty", ""),
        ("literal_unset", "<unset>"),
    ),
)
def test_attempt_marker_distinguishes_absent_empty_and_literal_unset_runtime_values(
    observation_kind: Literal["absent", "empty", "literal_unset"],
    expected_value: str | None,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    if observation_kind == "absent":
        monkeypatch.delenv("UV", raising=False)
        monkeypatch.delenv("UV_RUN_RECURSION_DEPTH", raising=False)
    elif observation_kind == "empty":
        monkeypatch.setenv("UV", "")
        monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", "")
    else:
        monkeypatch.setenv("UV", "<unset>")
        monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", "<unset>")
    process = runner.observed_g2_adjoint_process()
    marker_path = tmp_path / "attempt.json"
    marker = runner.create_g2_adjoint_attempt_marker(
        marker_path,
        datetime(2026, 9, 4, tzinfo=UTC),
        process,
    )

    assert process.uv_executable == expected_value
    assert process.uv_run_recursion_depth == expected_value
    assert next(item.value for item in marker.environment if item.name == "UV") == expected_value
    assert marker.process.uv_executable == expected_value
    assert marker.process.uv_run_recursion_depth == expected_value
    serialized_marker = json.loads(marker_path.read_bytes())
    assert serialized_marker["process"]["uv_executable"] == expected_value
    assert serialized_marker["process"]["uv_run_recursion_depth"] == expected_value
    assert (
        next(item["value"] for item in serialized_marker["environment"] if item["name"] == "UV")
        == expected_value
    )
    with pytest.raises(RuntimeError, match="production invocation is not frozen"):
        runner.require_frozen_g2_adjoint_invocation(
            Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            marker.process,
        )


@pytest.mark.parametrize(
    "environment_name",
    (
        "VIRTUAL_ENV",
        "UV_CACHE_DIR",
        "UV",
        "UV_RUN_RECURSION_DEPTH",
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "PYTHONDONTWRITEBYTECODE",
        "PYTHONPYCACHEPREFIX",
    ),
)
def test_runtime_guard_rejects_every_observable_environment_drift(
    environment_name: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    for item in runner._frozen_environment():
        assert item.value is not None
        monkeypatch.setenv(item.name, item.value)
    monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", G2_ADJOINT_UV_RUN_RECURSION_DEPTH)
    monkeypatch.setattr(runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        runner,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        ("1", "1", "1", "1"),
    )
    monkeypatch.setattr(runner, "PYCACHE_PREFIX", tmp_path / "absent-cache")
    monkeypatch.setenv(environment_name, "hostile-runtime-drift")

    with pytest.raises(RuntimeError, match="runtime environment"):
        runner.require_frozen_g2_adjoint_runtime_environment()


@pytest.mark.parametrize(
    "mutation_kind",
    (
        "working_directory",
        "python_executable",
        "orig_python_executable",
        "orig_module",
        "process_output",
        "same_basename_uv",
        "uv_depth",
    ),
)
def test_invocation_guard_rejects_every_observable_process_drift(
    mutation_kind: Literal[
        "working_directory",
        "python_executable",
        "orig_python_executable",
        "orig_module",
        "process_output",
        "same_basename_uv",
        "uv_depth",
    ],
) -> None:
    process = _process()
    update: dict[str, object]
    if mutation_kind == "working_directory":
        update = {"working_directory": "/tmp/hostile-working-directory"}
    elif mutation_kind == "python_executable":
        update = {"python_executable": "/tmp/hostile-python"}
    elif mutation_kind == "orig_python_executable":
        update = {"original_argv": ("/tmp/hostile-python", *process.original_argv[1:])}
    elif mutation_kind == "orig_module":
        update = {
            "original_argv": (
                process.original_argv[0],
                "-m",
                "ns_persistence.experiments.hostile",
                *process.original_argv[3:],
            )
        }
    elif mutation_kind == "process_output":
        update = {
            "process_argv": (
                process.process_argv[0],
                "--output-directory",
                "research/runs/hostile",
            )
        }
    elif mutation_kind == "same_basename_uv":
        update = {"uv_executable": "/tmp/hostile/uv"}
    else:
        update = {"uv_run_recursion_depth": "2"}
    mutated = process.model_copy(update=update)

    with pytest.raises(RuntimeError, match="production invocation"):
        runner.require_frozen_g2_adjoint_invocation(
            Path(G2_ADJOINT_CHECKPOINT_DIRECTORY),
            mutated,
        )


def test_git_status_retains_expanded_untracked_and_cross_boundary_rename(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    subprocess.run(("git", "init", "-q"), cwd=repository, check=True)
    old_path = repository / "tracked old.txt"
    old_path.write_text("tracked\n", encoding="utf-8")
    subprocess.run(("git", "add", "tracked old.txt"), cwd=repository, check=True)
    subprocess.run(
        (
            "git",
            "-c",
            "user.name=Gate 8B Test",
            "-c",
            "user.email=gate8b@example.invalid",
            "commit",
            "-qm",
            "fixture",
        ),
        cwd=repository,
        check=True,
    )
    subprocess.run(
        ("git", "mv", "tracked old.txt", "renamed new.txt"),
        cwd=repository,
        check=True,
    )
    nested = repository / "expanded" / "nested.txt"
    nested.parent.mkdir()
    nested.write_text("untracked\n", encoding="utf-8")
    monkeypatch.setattr(runner, "PROJECT_ROOT", repository)

    status = runner._git_status()

    assert tuple(entry.paths() for entry in status.entries) == (
        ("renamed new.txt", "tracked old.txt"),
        ("expanded/nested.txt",),
    )
    assert status.excluding(("renamed new.txt",)) == status
    assert tuple(entry.paths() for entry in status.excluding(("expanded",)).entries) == (
        ("renamed new.txt", "tracked old.txt"),
    )


def test_no_test_creates_canonical_gate8b_paths() -> None:
    assert not (runner.PROJECT_ROOT / G2_ADJOINT_ATTEMPT_MARKER_PATH).exists()
    assert not (runner.PROJECT_ROOT / G2_ADJOINT_CHECKPOINT_DIRECTORY).exists()
    assert not Path(G2_ADJOINT_PYCACHE_PREFIX).exists()
