from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Sequence
from hashlib import sha256
from math import isfinite
from pathlib import Path
from time import monotonic
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import (
    g2_post_horizon_independent_verifier as independent,
)
from ns_persistence.experiments import g2_post_horizon_peak_refinement as primary

type Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
type CommitDigest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{40}$")]
type NonblankText = Annotated[str, Strict(), Field(min_length=1)]
type ByteCount = Annotated[int, Strict(), Field(gt=0)]
type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type PositiveCount = Annotated[int, Strict(), Field(gt=0)]
type PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
type NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
type EvidencePath = Path
type ExitCode = Literal[0, 1]
type SourceRole = Literal[
    "package_configuration",
    "lockfile",
    "frozen_configuration",
    "independent_seal_amendment",
    "peak_refinement_plan",
    "python_design",
    "independent_implementation",
    "primary_implementation",
    "seal_implementation",
    "independent_tests",
    "primary_tests",
    "seal_tests",
]
type AuthorityRole = Literal[
    "n24_reconnaissance_result",
    "n48_fixed_field_reevaluation_result",
    "n48_trajectory_diagnostic_result",
    "initial_n48_integrated_state",
    "accepted_iteration_5_n48_integrated_state",
]
type RunIdentifier = Annotated[str, Strict(), Field(pattern=r"^[a-z0-9][a-z0-9._-]*$")]
type ObservableKind = Literal["smooth", "peak_time", "chi", "collocation"]
type SealFailurePhase = Literal[
    "input",
    "source",
    "verification",
    "serialization",
    "filesystem",
    "publication",
]


SCIENTIFIC_CEILING: Literal["resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"] = (
    "resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"
)
SEAL_FILE_SUFFIX = ".partial"
FAILURE_FILE_SUFFIX = ".infrastructure-invalid.json"

SOURCE_ROLE_PATHS: tuple[tuple[SourceRole, primary.G2AuthorizedSourcePath], ...] = (
    ("package_configuration", "pyproject.toml"),
    ("frozen_configuration", "research/g2-post-horizon-frozen-config.json"),
    (
        "independent_seal_amendment",
        "research/g2-post-horizon-independent-seal-amendment.md",
    ),
    ("peak_refinement_plan", "research/g2-post-horizon-peak-refinement-plan.md"),
    ("python_design", "research/g2-post-horizon-python-design.md"),
    (
        "independent_implementation",
        "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
    ),
    (
        "primary_implementation",
        "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
    ),
    ("seal_implementation", "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py"),
    ("independent_tests", "tests/test_g2_post_horizon_independent_verifier.py"),
    ("primary_tests", "tests/test_g2_post_horizon_peak_refinement.py"),
    ("seal_tests", "tests/test_g2_post_horizon_e2_seal.py"),
    ("lockfile", "uv.lock"),
)

AUTHORITY_IDENTITIES: tuple[tuple[AuthorityRole, Digest], ...] = (
    ("n24_reconnaissance_result", primary.SOURCE_RECONNAISSANCE_RESULT_SHA256),
    ("n48_fixed_field_reevaluation_result", primary.SOURCE_FIXED_FIELD_RESULT_SHA256),
    ("n48_trajectory_diagnostic_result", primary.SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256),
    ("initial_n48_integrated_state", primary.INITIAL_INTEGRATED_STATE_SHA256),
    (
        "accepted_iteration_5_n48_integrated_state",
        primary.FIFTH_INTEGRATED_STATE_SHA256,
    ),
)

logger = logging.getLogger(__name__)


class G2SealError(ValueError):
    pass


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class G2SealSourceFile(_StrictFrozenModel):
    role: SourceRole
    path: primary.G2AuthorizedSourcePath
    byte_count: ByteCount
    sha256: Digest


class G2SealDirtyPath(_StrictFrozenModel):
    status: NonblankText
    path: NonblankText
    byte_count: NonnegativeCount
    sha256: Digest


class G2SealAuthoritativeInput(_StrictFrozenModel):
    role: AuthorityRole
    sha256: Digest


class G2SealAuthorityRegistry(_StrictFrozenModel):
    inputs: tuple[G2SealAuthoritativeInput, ...]

    @model_validator(mode="after")
    def identities_are_exact(self) -> Self:
        if tuple((item.role, item.sha256) for item in self.inputs) != AUTHORITY_IDENTITIES:
            raise ValueError("authoritative input registry changed")
        return self


class G2ObservableRegistryEntry(_StrictFrozenModel):
    observable: RunIdentifier
    kind: ObservableKind


class G2RunProvenanceRow(_StrictFrozenModel):
    run_id: RunIdentifier
    rung: Literal["G2"]
    initial_enstrophy: PositiveScalar
    terminal_time: NonnegativeScalar
    viscosity: PositiveScalar
    grid_size: PositiveCount
    time_step: PositiveScalar
    dealias: Literal["strict_abs_k_lt_N_over_3"]
    optimizer: Literal["none_fixed_field_replay"]
    iterations: Literal[0]
    wall_seconds: NonnegativeScalar
    terminal_enstrophy: NonnegativeScalar
    terminal_enstrophy_ratio: NonnegativeScalar
    status: Literal["completed"]

    @model_validator(mode="after")
    def row_matches_configuration(self) -> Self:
        configuration = next(
            (
                item
                for item in primary.frozen_g2_post_horizon_protocol().configurations
                if f"-{item.configuration_id}-" in self.run_id
            ),
            None,
        )
        expected_ratio = self.terminal_enstrophy / self.initial_enstrophy**1.5
        if (
            configuration is None
            or self.terminal_time != primary.T_POST
            or self.viscosity != 0.01
            or self.grid_size != configuration.grid_size
            or self.time_step != configuration.time_step
            or not isfinite(expected_ratio)
            or self.terminal_enstrophy_ratio != expected_ratio
        ):
            raise ValueError("G2 provenance row does not match its configuration")
        return self


class G2NumericalIdentityFile(_StrictFrozenModel):
    path: Literal[
        "balance-prefixes.jsonl",
        "native-ledger.jsonl",
        "states.bin",
    ]
    byte_count: ByteCount
    sha256: Digest


class G2NumericalIdentityRow(_StrictFrozenModel):
    run_id: RunIdentifier
    initial_state_sha256: Digest
    envelope_without_resources: NonblankText
    files: tuple[G2NumericalIdentityFile, ...]


class G2NumericalIdentityRegistry(_StrictFrozenModel):
    rows: tuple[G2NumericalIdentityRow, ...]

    @model_validator(mode="after")
    def coverage_is_exact(self) -> Self:
        if tuple(row.run_id for row in self.rows) != expected_run_ids():
            raise ValueError("numerical identity run coverage changed")
        return self


class G2ProvenanceRegistry(_StrictFrozenModel):
    rows: tuple[G2RunProvenanceRow, ...]

    @model_validator(mode="after")
    def coverage_is_exact(self) -> Self:
        if tuple(row.run_id for row in self.rows) != expected_run_ids():
            raise ValueError("G2 provenance run coverage changed")
        return self


class G2OriginalEvidence(_StrictFrozenModel):
    checkpoint_tree_sha256: Digest
    attempt_marker_sha256: Digest
    campaign_report_sha256: Digest
    artifact_index_sha256: Digest
    source_closure_sha256: Digest
    head_commit: CommitDigest
    frozen_config_sha256: Digest
    authoritative_inputs_sha256: Digest
    canonical_run_ids: tuple[RunIdentifier, ...]
    candidate_status: Literal["candidate_scientific_passed"]
    numerical_identity_sha256: Digest
    aggregate_sha256: Digest


class G2PublicReplayEvidence(_StrictFrozenModel):
    input_checkpoint_tree_sha256: Digest
    attempt_marker_sha256: Digest
    replay_report_sha256: Digest
    artifact_index_sha256: Digest
    checkpoint_tree_sha256: Digest
    source_closure_sha256: Digest
    head_commit: CommitDigest
    frozen_config_sha256: Digest
    authoritative_inputs_sha256: Digest
    canonical_run_ids: tuple[RunIdentifier, ...]
    coverage_count: Literal[12]
    candidate_status: Literal["candidate_scientific_passed"]
    numerical_identity_sha256: Digest
    aggregate_sha256: Digest
    passed: Literal[True]


class G2IndependentEvidence(_StrictFrozenModel):
    input_checkpoint_tree_sha256: Digest
    attempt_marker_sha256: Digest
    verifier_source_sha256: Digest
    verifier_tests_sha256: Digest
    seal_source_sha256: Digest
    seal_tests_sha256: Digest
    report_sha256: Digest
    artifact_index_sha256: Digest
    artifact_tree_sha256: Digest
    source_closure_sha256: Digest
    head_commit: CommitDigest
    frozen_config_sha256: Digest
    authoritative_inputs_sha256: Digest
    canonical_reference_run_ids: tuple[RunIdentifier, ...]
    archived_aggregate_sha256: Digest
    recomputed_aggregate_sha256: Digest
    reconstructed_status: Literal["candidate_scientific_passed"]
    reference_reintegration_passed: Literal[True]
    aggregate_recomputation_passed: Literal[True]
    implementation_independent: Literal[True]


class G2PostHorizonE2SealPayload(_StrictFrozenModel):
    schema_version: Literal["g2-post-horizon-e2-seal-v1"]
    run_id: Literal["g2-post-horizon-e2-seal"]
    final_status: Literal["scientific_passed"]
    plan_sha256: Digest
    design_sha256: Digest
    amendment_sha256: Digest
    frozen_config_sha256: Digest
    head_commit: CommitDigest
    source_snapshot_before_sha256: Digest
    source_snapshot_after_sha256: Digest
    source_files: tuple[G2SealSourceFile, ...]
    dirty_paths: tuple[G2SealDirtyPath, ...]
    authoritative_inputs: tuple[G2SealAuthoritativeInput, ...]
    original: G2OriginalEvidence
    public_replay: G2PublicReplayEvidence
    independent: G2IndependentEvidence
    observable_registry: tuple[G2ObservableRegistryEntry, ...]
    provenance_rows: tuple[G2RunProvenanceRow, ...]
    provenance_rows_sha256: Digest
    evidence_tier: Literal["E2"]
    scientific_ceiling: Literal["resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"]
    clay_door: Literal["none"]
    classification: Literal["calibration_reconnaissance"]
    eta_tau_sigma: Literal["undefined"]

    @model_validator(mode="after")
    def pass_only_dependencies_reconstruct(self) -> Self:
        expected_source_pairs = tuple((role, path) for role, path in SOURCE_ROLE_PATHS)
        source_pairs = tuple((item.role, item.path) for item in self.source_files)
        source_authorization = primary.G2SourceAuthorization(
            head_commit=self.head_commit,
            git_status_porcelain="",
            files=tuple(
                primary.G2AuthorizedSourceFile(path=item.path, sha256=item.sha256)
                for item in self.source_files
            ),
        )
        source_digest = _source_authorization_digest(source_authorization)
        authority_registry = G2SealAuthorityRegistry(inputs=self.authoritative_inputs)
        authority_digest = _model_digest(authority_registry)
        canonical_run_ids = expected_run_ids()
        expected_references = independent.expected_reference_run_ids()
        expected_observables = _expected_observable_registry(len(self.observable_registry) == 47)
        provenance_digest = _model_digest(G2ProvenanceRegistry(rows=self.provenance_rows))
        if (
            self.plan_sha256 != primary.PLAN_SHA256
            or self.design_sha256 != primary.DESIGN_SHA256
            or self.amendment_sha256 != primary.AMENDMENT_SHA256
            or self.frozen_config_sha256 != primary.FROZEN_CONFIG_SHA256
            or self.source_snapshot_before_sha256 != source_digest
            or self.source_snapshot_before_sha256 != self.source_snapshot_after_sha256
            or source_pairs != expected_source_pairs
            or self.dirty_paths
            or self.original.canonical_run_ids != canonical_run_ids
            or self.public_replay.canonical_run_ids != canonical_run_ids
            or self.independent.canonical_reference_run_ids != expected_references
            or tuple(row.run_id for row in self.provenance_rows) != canonical_run_ids
            or self.observable_registry != expected_observables
            or self.provenance_rows_sha256 != provenance_digest
            or self.original.head_commit != self.head_commit
            or self.public_replay.head_commit != self.head_commit
            or self.independent.head_commit != self.head_commit
            or self.original.source_closure_sha256 != self.source_snapshot_before_sha256
            or self.public_replay.source_closure_sha256 != self.source_snapshot_before_sha256
            or self.independent.source_closure_sha256 != self.source_snapshot_before_sha256
            or self.original.frozen_config_sha256 != self.frozen_config_sha256
            or self.public_replay.frozen_config_sha256 != self.frozen_config_sha256
            or self.independent.frozen_config_sha256 != self.frozen_config_sha256
            or self.original.authoritative_inputs_sha256 != authority_digest
            or self.public_replay.authoritative_inputs_sha256 != authority_digest
            or self.independent.authoritative_inputs_sha256 != authority_digest
            or self.public_replay.input_checkpoint_tree_sha256
            != self.original.checkpoint_tree_sha256
            or self.independent.input_checkpoint_tree_sha256 != self.original.checkpoint_tree_sha256
            or self.public_replay.numerical_identity_sha256
            != self.original.numerical_identity_sha256
            or self.public_replay.aggregate_sha256 != self.original.aggregate_sha256
            or self.independent.archived_aggregate_sha256 != self.original.aggregate_sha256
        ):
            raise ValueError("E2 seal dependency graph does not reconstruct")
        return self


class G2PostHorizonE2Seal(_StrictFrozenModel):
    payload: G2PostHorizonE2SealPayload
    seal_sha256: Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        if self.seal_sha256 != _model_digest(self.payload):
            raise ValueError("E2 seal digest does not reconstruct")
        return self


class G2SealInputPaths(_StrictFrozenModel):
    original_directory: EvidencePath
    replay_directory: EvidencePath
    independent_directory: EvidencePath
    output_file: EvidencePath

    @model_validator(mode="after")
    def paths_are_absolute_and_distinct(self) -> Self:
        paths = (
            self.original_directory,
            self.replay_directory,
            self.independent_directory,
            self.output_file,
        )
        if any(not path.is_absolute() or path == Path("/") for path in paths):
            raise ValueError("E2 seal paths must be absolute and scoped")
        if len({path.resolve() for path in paths}) != len(paths):
            raise ValueError("E2 seal paths must be distinct")
        output_paths = (
            self.output_file.resolve(),
            (self.output_file.parent / f".{self.output_file.name}{SEAL_FILE_SUFFIX}").resolve(),
            self.output_file.with_name(f"{self.output_file.name}{FAILURE_FILE_SUFFIX}").resolve(),
        )
        input_directories = (
            self.original_directory.resolve(),
            self.replay_directory.resolve(),
            self.independent_directory.resolve(),
        )
        if any(
            output_path.is_relative_to(input_directory)
            for output_path in output_paths
            for input_directory in input_directories
        ):
            raise ValueError("E2 seal output paths must be outside every evidence tree")
        return self


class G2SealInfrastructureInvalidPayload(_StrictFrozenModel):
    kind: Literal["infrastructure_invalid"]
    schema_version: Literal["g2-post-horizon-e2-seal-infrastructure-invalid-v1"]
    status: Literal["infrastructure_invalid"]
    phase: SealFailurePhase
    error_type: NonblankText
    message: NonblankText
    plan_sha256: Digest
    design_sha256: Digest
    amendment_sha256: Digest
    frozen_config_sha256: Digest
    command: tuple[NonblankText, ...]
    original_directory: NonblankText
    replay_directory: NonblankText
    independent_directory: NonblankText
    output_file: NonblankText
    started_monotonic: NonnegativeScalar
    ended_monotonic: NonnegativeScalar
    observed_process_id: ByteCount
    process_rss_bytes: NonnegativeCount
    available_disk_bytes: NonnegativeCount
    source_snapshot_sha256: Digest | None
    original_tree_sha256: Digest | None
    replay_tree_sha256: Digest | None
    independent_tree_sha256: Digest | None

    @model_validator(mode="after")
    def failure_reconstructs(self) -> Self:
        if (
            self.plan_sha256 != primary.PLAN_SHA256
            or self.design_sha256 != primary.DESIGN_SHA256
            or self.amendment_sha256 != primary.AMENDMENT_SHA256
            or self.frozen_config_sha256 != primary.FROZEN_CONFIG_SHA256
            or not self.command
            or self.ended_monotonic < self.started_monotonic
        ):
            raise ValueError("E2 seal infrastructure outcome does not reconstruct")
        return self


class G2SealInfrastructureInvalid(_StrictFrozenModel):
    payload: G2SealInfrastructureInvalidPayload
    failure_sha256: Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        if self.failure_sha256 != _model_digest(self.payload):
            raise ValueError("E2 seal failure digest does not reconstruct")
        return self


def _model_digest(model: BaseModel) -> Digest:
    return sha256(model.model_dump_json().encode("utf-8")).hexdigest()


def _expected_observable_registry(include_chi: bool) -> tuple[G2ObservableRegistryEntry, ...]:
    return tuple(
        G2ObservableRegistryEntry(observable=name, kind=kind)
        for name, kind in primary._expected_observable_kinds(include_chi).items()
    )


def expected_run_ids() -> tuple[RunIdentifier, ...]:
    protocol = primary.frozen_g2_post_horizon_protocol()
    return tuple(
        f"g2-post-{configuration.configuration_id}-{role}"
        for configuration in protocol.configurations
        for role in protocol.roles
    )


def _source_authorization_digest(authorization: primary.G2SourceAuthorization) -> Digest:
    return _model_digest(authorization)


def _authority_registry() -> G2SealAuthorityRegistry:
    return G2SealAuthorityRegistry(
        inputs=tuple(
            G2SealAuthoritativeInput(role=role, sha256=digest)
            for role, digest in AUTHORITY_IDENTITIES
        )
    )


def sign_e2_seal(payload: G2PostHorizonE2SealPayload) -> G2PostHorizonE2Seal:
    return G2PostHorizonE2Seal(payload=payload, seal_sha256=_model_digest(payload))


def _load_primary_attempt(directory: EvidencePath) -> primary.G2AttemptMarker:
    return primary.G2AttemptMarker.model_validate_json(
        (directory / "attempt.json").read_bytes(), strict=True
    )


def _numerical_identity_registry(
    report: primary.G2CampaignReport,
) -> G2NumericalIdentityRegistry:
    rows = tuple(
        G2NumericalIdentityRow(
            run_id=manifest.payload.run_id,
            initial_state_sha256=manifest.payload.initial_state_sha256,
            envelope_without_resources=manifest.payload.envelope.model_dump_json(
                exclude={"resources"}
            ),
            files=tuple(
                G2NumericalIdentityFile(
                    path=item.path,
                    byte_count=item.byte_count,
                    sha256=item.sha256,
                )
                for item in manifest.payload.files
                if item.path != "failure.json"
            ),
        )
        for manifest in report.run_manifests
    )
    return G2NumericalIdentityRegistry(rows=rows)


def _source_files(
    authorization: primary.G2SourceAuthorization,
    repository_root: EvidencePath = primary.PROJECT_ROOT,
) -> tuple[G2SealSourceFile, ...]:
    expected_paths = tuple(path for _role, path in SOURCE_ROLE_PATHS)
    if tuple(item.path for item in authorization.files) != expected_paths:
        raise G2SealError("source authorization does not cover the exact seal closure")
    authorization_by_path = {item.path: item.sha256 for item in authorization.files}
    rows: list[G2SealSourceFile] = []
    for role, relative_path in SOURCE_ROLE_PATHS:
        path = repository_root / relative_path
        if path.is_symlink() or not path.is_file():
            raise G2SealError("seal source closure contains a non-file")
        digest = primary._sha256_file(path)
        if digest != authorization_by_path[relative_path]:
            raise G2SealError("seal source closure bytes changed")
        rows.append(
            G2SealSourceFile(
                role=role,
                path=relative_path,
                byte_count=path.stat().st_size,
                sha256=digest,
            )
        )
    return tuple(rows)


def _provenance_rows(
    directory: EvidencePath,
    report: primary.G2CampaignReport,
) -> tuple[G2RunProvenanceRow, ...]:
    rows: list[G2RunProvenanceRow] = []
    for manifest in report.run_manifests:
        envelope = manifest.payload.envelope
        if not isinstance(envelope, primary.G2CompletedRun):
            raise G2SealError("E2 provenance requires twelve completed runs")
        samples = primary.load_run_samples(directory / manifest.payload.run_id)
        if not samples or samples[-1].step_index != manifest.payload.configuration.step_count:
            raise G2SealError("E2 provenance does not reach the terminal endpoint")
        initial_enstrophy = samples[0].enstrophy
        terminal_enstrophy = samples[-1].enstrophy
        rows.append(
            G2RunProvenanceRow(
                run_id=manifest.payload.run_id,
                rung="G2",
                initial_enstrophy=initial_enstrophy,
                terminal_time=primary.T_POST,
                viscosity=0.01,
                grid_size=manifest.payload.configuration.grid_size,
                time_step=manifest.payload.configuration.time_step,
                dealias="strict_abs_k_lt_N_over_3",
                optimizer="none_fixed_field_replay",
                iterations=0,
                wall_seconds=(
                    envelope.resources.ended_monotonic - envelope.resources.started_monotonic
                ),
                terminal_enstrophy=terminal_enstrophy,
                terminal_enstrophy_ratio=(terminal_enstrophy / initial_enstrophy**1.5),
                status="completed",
            )
        )
    return G2ProvenanceRegistry(rows=tuple(rows)).rows


def _require_primary_success(
    report: primary.G2CampaignReport,
    mode: Literal["run", "replay"],
) -> None:
    if (
        report.mode != mode
        or not report.all_runs_completed
        or not report.all_run_resolution_gates_passed
        or report.decision is None
        or report.decision.status != "candidate_scientific_passed"
        or report.aggregate is None
        or len(report.run_manifests) != 12
        or report.public_reintegration_passed is (mode == "run")
    ):
        raise G2SealError(f"{mode} campaign is not a complete passing candidate")


def _require_independent_success(
    archive: independent.IndependentPublishedArchive,
) -> None:
    payload = archive.report.payload
    aggregate = payload.aggregate_audit
    if (
        not payload.verification_passed
        or not payload.implementation_independent
        or payload.reconstructed_status != "candidate_scientific_passed"
        or not payload.aggregate_recomputed
        or not aggregate.comparisons_passed
        or aggregate.reconstructed_status != "candidate_scientific_passed"
        or aggregate.archived_aggregate_sha256 is None
        or aggregate.recomputed_aggregate_sha256 is None
        or tuple(item.role for item in payload.reference_reintegrations)
        != primary.frozen_g2_post_horizon_protocol().roles
        or not all(item.passed for item in payload.reference_reintegrations)
    ):
        raise G2SealError("independent verification is not a complete passing archive")


def _source_authorization_from_independent(
    archive: independent.IndependentPublishedArchive,
) -> primary.G2SourceAuthorization:
    return primary.G2SourceAuthorization.model_validate(
        archive.attempt.source_authorization_before.model_dump(), strict=True
    )


def build_e2_seal(paths: G2SealInputPaths) -> G2PostHorizonE2Seal:
    original = primary.load_campaign_report(paths.original_directory)
    replay = primary.load_campaign_report(paths.replay_directory)
    original_index = primary.load_campaign_artifact_index(paths.original_directory)
    replay_index = primary.load_campaign_artifact_index(paths.replay_directory)
    original_attempt = _load_primary_attempt(paths.original_directory)
    replay_attempt = _load_primary_attempt(paths.replay_directory)
    independent_archive = independent.load_independent_publication(paths.independent_directory)
    _require_primary_success(original, "run")
    _require_primary_success(replay, "replay")
    _require_independent_success(independent_archive)

    original_authorization = original_attempt.source_authorization
    replay_authorization = replay_attempt.source_authorization
    independent_authorization = _source_authorization_from_independent(independent_archive)
    original_source_digest = _source_authorization_digest(original_authorization)
    independent_payload = independent_archive.report.payload
    if (
        original.source_authorization_after != original_authorization
        or replay.source_authorization_after != replay_authorization
        or original_authorization != replay_authorization
        or original_authorization != independent_authorization
        or independent_payload.source_authorization_before_sha256 != original_source_digest
        or independent_payload.source_authorization_after_sha256 != original_source_digest
    ):
        raise G2SealError("original, replay, and independent source closures differ")
    primary.require_source_authorization_unchanged(original_authorization)

    original_identity = _numerical_identity_registry(original)
    replay_identity = _numerical_identity_registry(replay)
    if original_identity != replay_identity:
        raise G2SealError("public replay numerical identity differs from original")
    if original.aggregate != replay.aggregate or original.aggregate is None:
        raise G2SealError("public replay aggregate differs from original")
    original_aggregate_sha256 = _model_digest(original.aggregate)
    aggregate_audit = independent_payload.aggregate_audit
    independent_recomputed_aggregate = aggregate_audit.recomputed_aggregate_sha256
    if (
        aggregate_audit.archived_aggregate_sha256 != original_aggregate_sha256
        or independent_recomputed_aggregate is None
    ):
        raise G2SealError("independent aggregate is not bound to the original aggregate")
    if (
        replay.input_checkpoint_tree_sha256 != original_index.tree_sha256
        or independent_payload.input_checkpoint_tree_sha256 != original_index.tree_sha256
        or independent_archive.attempt.input_checkpoint_tree_sha256 != original_index.tree_sha256
    ):
        raise G2SealError("verification inputs do not name the original checkpoint tree")
    if independent_payload.input_campaign_report_sha256 != primary._sha256_file(
        paths.original_directory / primary.CAMPAIGN_REPORT_NAME
    ) or independent_payload.input_attempt_marker_sha256 != primary._sha256_file(
        paths.original_directory / "attempt.json"
    ):
        raise G2SealError("independent verification input identities changed")

    authority_registry = _authority_registry()
    authority_digest = _model_digest(authority_registry)
    source_files = _source_files(original_authorization)
    source_by_path = {item.path: item.sha256 for item in source_files}
    if (
        independent_payload.verifier_source_sha256
        != source_by_path["src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py"]
        or independent_payload.verifier_tests_sha256
        != source_by_path["tests/test_g2_post_horizon_independent_verifier.py"]
        or independent_payload.seal_source_sha256
        != source_by_path["src/ns_persistence/experiments/g2_post_horizon_e2_seal.py"]
        or independent_payload.seal_tests_sha256
        != source_by_path["tests/test_g2_post_horizon_e2_seal.py"]
    ):
        raise G2SealError("independent verifier or seal source identity changed")

    provenance_rows = _provenance_rows(paths.original_directory, original)
    provenance_digest = _model_digest(G2ProvenanceRegistry(rows=provenance_rows))
    observable_registry = tuple(
        G2ObservableRegistryEntry(observable=row.observable, kind=row.kind)
        for row in original.aggregate.refinement_rows
    )
    original_report_sha256 = primary._sha256_file(
        paths.original_directory / primary.CAMPAIGN_REPORT_NAME
    )
    replay_report_sha256 = primary._sha256_file(
        paths.replay_directory / primary.CAMPAIGN_REPORT_NAME
    )
    independent_report_sha256 = primary._sha256_file(
        paths.independent_directory / independent.INDEPENDENT_REPORT_NAME
    )
    payload = G2PostHorizonE2SealPayload(
        schema_version="g2-post-horizon-e2-seal-v1",
        run_id="g2-post-horizon-e2-seal",
        final_status="scientific_passed",
        plan_sha256=primary.PLAN_SHA256,
        design_sha256=primary.DESIGN_SHA256,
        amendment_sha256=primary.AMENDMENT_SHA256,
        frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
        head_commit=original_authorization.head_commit,
        source_snapshot_before_sha256=original_source_digest,
        source_snapshot_after_sha256=original_source_digest,
        source_files=source_files,
        dirty_paths=(),
        authoritative_inputs=authority_registry.inputs,
        original=G2OriginalEvidence(
            checkpoint_tree_sha256=original_index.tree_sha256,
            attempt_marker_sha256=primary._sha256_file(paths.original_directory / "attempt.json"),
            campaign_report_sha256=original_report_sha256,
            artifact_index_sha256=primary._sha256_file(
                paths.original_directory / primary.ARTIFACT_INDEX_NAME
            ),
            source_closure_sha256=original_source_digest,
            head_commit=original_authorization.head_commit,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_run_ids=expected_run_ids(),
            candidate_status="candidate_scientific_passed",
            numerical_identity_sha256=_model_digest(original_identity),
            aggregate_sha256=original_aggregate_sha256,
        ),
        public_replay=G2PublicReplayEvidence(
            input_checkpoint_tree_sha256=original_index.tree_sha256,
            attempt_marker_sha256=primary._sha256_file(paths.replay_directory / "attempt.json"),
            replay_report_sha256=replay_report_sha256,
            artifact_index_sha256=primary._sha256_file(
                paths.replay_directory / primary.ARTIFACT_INDEX_NAME
            ),
            checkpoint_tree_sha256=replay_index.tree_sha256,
            source_closure_sha256=original_source_digest,
            head_commit=original_authorization.head_commit,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_run_ids=expected_run_ids(),
            coverage_count=12,
            candidate_status="candidate_scientific_passed",
            numerical_identity_sha256=_model_digest(replay_identity),
            aggregate_sha256=original_aggregate_sha256,
            passed=True,
        ),
        independent=G2IndependentEvidence(
            input_checkpoint_tree_sha256=original_index.tree_sha256,
            attempt_marker_sha256=(
                independent_archive.index.payload.independent_attempt_marker_sha256
            ),
            verifier_source_sha256=independent_payload.verifier_source_sha256,
            verifier_tests_sha256=independent_payload.verifier_tests_sha256,
            seal_source_sha256=independent_payload.seal_source_sha256,
            seal_tests_sha256=independent_payload.seal_tests_sha256,
            report_sha256=independent_report_sha256,
            artifact_index_sha256=primary._sha256_file(
                paths.independent_directory / independent.INDEPENDENT_INDEX_NAME
            ),
            artifact_tree_sha256=independent_archive.index.tree_sha256,
            source_closure_sha256=original_source_digest,
            head_commit=original_authorization.head_commit,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_reference_run_ids=independent.expected_reference_run_ids(),
            archived_aggregate_sha256=original_aggregate_sha256,
            recomputed_aggregate_sha256=independent_recomputed_aggregate,
            reconstructed_status="candidate_scientific_passed",
            reference_reintegration_passed=True,
            aggregate_recomputation_passed=True,
            implementation_independent=True,
        ),
        observable_registry=observable_registry,
        provenance_rows=provenance_rows,
        provenance_rows_sha256=provenance_digest,
        evidence_tier="E2",
        scientific_ceiling=SCIENTIFIC_CEILING,
        clay_door="none",
        classification="calibration_reconnaissance",
        eta_tau_sigma="undefined",
    )
    return sign_e2_seal(payload)


def _write_fsynced(path: EvidencePath, payload: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _validate_output_file(output_file: EvidencePath) -> None:
    parent = output_file.parent
    partial = parent / f".{output_file.name}{SEAL_FILE_SUFFIX}"
    if (
        not output_file.is_absolute()
        or output_file == Path("/")
        or parent.is_symlink()
        or not parent.is_dir()
        or output_file.exists()
        or output_file.is_symlink()
        or partial.exists()
        or partial.is_symlink()
    ):
        raise G2SealError("E2 seal destination is not publishable")


def _stage_e2_seal(
    output_file: EvidencePath,
    seal: G2PostHorizonE2Seal,
) -> EvidencePath:
    _validate_output_file(output_file)
    partial = output_file.parent / f".{output_file.name}{SEAL_FILE_SUFFIX}"
    _write_fsynced(partial, seal.model_dump_json().encode("utf-8") + b"\n")
    strict = G2PostHorizonE2Seal.model_validate_json(partial.read_bytes(), strict=True)
    if strict != seal:
        raise G2SealError("E2 seal strict reload changed")
    return partial


def _authorization_from_seal(
    seal: G2PostHorizonE2Seal,
) -> primary.G2SourceAuthorization:
    payload = seal.payload
    authorization = primary.G2SourceAuthorization(
        head_commit=payload.head_commit,
        git_status_porcelain="",
        files=tuple(
            primary.G2AuthorizedSourceFile(path=item.path, sha256=item.sha256)
            for item in payload.source_files
        ),
    )
    if _source_authorization_digest(authorization) != payload.source_snapshot_after_sha256:
        raise G2SealError("seal source closure does not authorize its payload")
    return authorization


def create_and_publish_e2_seal(
    paths: G2SealInputPaths,
) -> G2PostHorizonE2Seal:
    seal = build_e2_seal(paths)
    partial = _stage_e2_seal(paths.output_file, seal)
    reconstructed = build_e2_seal(paths)
    if reconstructed != seal:
        raise G2SealError("O/R/I artifacts changed before E2 seal publication")
    source_authorization = _authorization_from_seal(reconstructed)
    primary.require_source_authorization_unchanged(source_authorization)
    primary._rename_noreplace(partial, paths.output_file)
    try:
        primary._fsync_directory(paths.output_file.parent)
    except OSError:
        paths.output_file.unlink(missing_ok=True)
        raise
    return seal


def load_and_validate_e2_seal(paths: G2SealInputPaths) -> G2PostHorizonE2Seal:
    sealed = G2PostHorizonE2Seal.model_validate_json(paths.output_file.read_bytes(), strict=True)
    expected = build_e2_seal(paths)
    if sealed != expected:
        raise G2SealError("E2 seal does not reconstruct from O/R/I artifacts")
    return sealed


def _failure_phase(error: Exception) -> SealFailurePhase:
    message = str(error).lower()
    if isinstance(error, FileExistsError) or "publish" in message or "destination" in message:
        return "publication"
    if isinstance(error, OSError):
        return "filesystem"
    if "source" in message or "head" in message or "authorization" in message:
        return "source"
    if "input" in message or "checkpoint" in message or "archive" in message:
        return "input"
    if "serial" in message or "digest" in message:
        return "serialization"
    return "verification"


def _available_disk_bytes(path: EvidencePath) -> NonnegativeCount:
    statistics = os.statvfs(path)
    return statistics.f_bavail * statistics.f_frsize


def _optional_primary_tree(directory: EvidencePath) -> Digest | None:
    try:
        return primary.load_campaign_artifact_index(directory).tree_sha256
    except (OSError, ValueError, RuntimeError):
        return None


def _optional_independent_tree(directory: EvidencePath) -> Digest | None:
    try:
        return independent.load_independent_publication(directory).index.tree_sha256
    except (OSError, ValueError, RuntimeError):
        return None


def _optional_source_snapshot(directory: EvidencePath) -> Digest | None:
    try:
        return _source_authorization_digest(_load_primary_attempt(directory).source_authorization)
    except (OSError, ValueError, RuntimeError):
        return None


def publish_seal_infrastructure_invalid(
    paths: G2SealInputPaths,
    command: tuple[NonblankText, ...],
    error: Exception,
    started_monotonic: NonnegativeScalar,
) -> G2SealInfrastructureInvalid:
    destination = paths.output_file.with_name(f"{paths.output_file.name}{FAILURE_FILE_SUFFIX}")
    partial = destination.parent / f".{destination.name}{SEAL_FILE_SUFFIX}"
    if (
        destination.exists()
        or destination.is_symlink()
        or partial.exists()
        or partial.is_symlink()
        or destination.parent.is_symlink()
        or not destination.parent.is_dir()
    ):
        raise G2SealError("E2 seal infrastructure destination is not publishable")
    payload = G2SealInfrastructureInvalidPayload(
        kind="infrastructure_invalid",
        schema_version="g2-post-horizon-e2-seal-infrastructure-invalid-v1",
        status="infrastructure_invalid",
        phase=_failure_phase(error),
        error_type=type(error).__name__,
        message=str(error) or type(error).__name__,
        plan_sha256=primary.PLAN_SHA256,
        design_sha256=primary.DESIGN_SHA256,
        amendment_sha256=primary.AMENDMENT_SHA256,
        frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
        command=command,
        original_directory=str(paths.original_directory),
        replay_directory=str(paths.replay_directory),
        independent_directory=str(paths.independent_directory),
        output_file=str(paths.output_file),
        started_monotonic=started_monotonic,
        ended_monotonic=monotonic(),
        observed_process_id=os.getpid(),
        process_rss_bytes=primary._maximum_resident_set_bytes(),
        available_disk_bytes=_available_disk_bytes(destination.parent),
        source_snapshot_sha256=_optional_source_snapshot(paths.original_directory),
        original_tree_sha256=_optional_primary_tree(paths.original_directory),
        replay_tree_sha256=_optional_primary_tree(paths.replay_directory),
        independent_tree_sha256=_optional_independent_tree(paths.independent_directory),
    )
    artifact = G2SealInfrastructureInvalid(
        payload=payload,
        failure_sha256=_model_digest(payload),
    )
    _write_fsynced(partial, artifact.model_dump_json().encode("utf-8") + b"\n")
    strict = G2SealInfrastructureInvalid.model_validate_json(partial.read_bytes(), strict=True)
    if strict != artifact:
        raise G2SealError("E2 seal infrastructure strict reload changed")
    primary._rename_noreplace(partial, destination)
    primary._fsync_directory(destination.parent)
    return artifact


def _parse_arguments(arguments: Sequence[NonblankText]) -> G2SealInputPaths:
    parser = argparse.ArgumentParser(
        description="Seal a passing original/replay/independent G2 evidence triple."
    )
    parser.add_argument("original", type=Path)
    parser.add_argument("replay", type=Path)
    parser.add_argument("independent", type=Path)
    parser.add_argument("output", type=Path)
    parsed = parser.parse_args(arguments)
    return G2SealInputPaths(
        original_directory=parsed.original,
        replay_directory=parsed.replay,
        independent_directory=parsed.independent,
        output_file=parsed.output,
    )


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    raw_arguments = tuple(sys.argv[1:] if arguments is None else arguments)
    started_monotonic = monotonic()
    try:
        paths = _parse_arguments(raw_arguments)
    except (ValueError, SystemExit) as error:
        logger.error("Invalid E2 seal invocation: %s", error)
        return 1
    command = tuple(sys.argv) if arguments is None else ("g2-post-horizon-e2-seal", *raw_arguments)
    try:
        create_and_publish_e2_seal(paths)
    except (G2SealError, OSError, RuntimeError, ValueError) as error:
        logger.error("G2 E2 seal failed: %s", error)
        try:
            publish_seal_infrastructure_invalid(paths, command, error, started_monotonic)
        except (G2SealError, OSError, RuntimeError, ValueError) as publication_error:
            logger.error("G2 E2 seal infrastructure publication failed: %s", publication_error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
