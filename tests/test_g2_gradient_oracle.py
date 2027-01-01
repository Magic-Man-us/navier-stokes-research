from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from hashlib import sha256
from math import exp, sqrt, tau
from pathlib import Path
from stat import S_ISDIR
from sys import float_info
from typing import Literal, Never
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence import g2_models, models, types
from ns_persistence.experiments import g2_gradient_oracle as g2_runner
from ns_persistence.g2_models import (
    G2_EPSILONS,
    G2_FIXTURE_MEMBER_NAMES,
    G2_SOURCE_CLOSURE_PATHS,
    G2_SOURCE_LOCKS,
    G2_TERMINAL_MEMBER_NAMES,
    G2ArchiveEvidence,
    G2ArchiveMember,
    G2AttemptMarker,
    G2DerivativeIdentityEvidence,
    G2EpsilonJvpEvidence,
    G2ExactReferenceEvidence,
    G2FileDigest,
    G2FixtureEvidence,
    G2GateVerdict,
    G2GitStatusSnapshot,
    G2GradientOracleConfig,
    G2GradientOraclePayload,
    G2GradientOracleReport,
    G2LedgerDocument,
    G2NonlinearJvpEvidence,
    G2ProcessEvidence,
    G2SignedDerivativeEvidence,
    G2SourceLock,
    G2StructuralEvidence,
    G2StructuralMeasurements,
    G2SupportArtifact,
    G2TerminalDifferenceEvidence,
    required_signed_derivative_gate_margin,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    ArtifactPath,
    FourierVelocityField,
    G2RunStatus,
    G2TangentQuantity,
    GatePassedFlag,
    NonblankText,
    Sha256Digest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_LOCKS = {
    "sources/arXiv-1605.05742-ayala-protas-2017.tex": (
        "55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7"
    ),
    "sources/arXiv-1909.00041-kang-yun-protas-2020.tex": (
        "d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384"
    ),
}

type TemporaryDirectory = Path


@pytest.fixture
def canonical_replay_import_state(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(g2_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)


def _digest(label: NonblankText) -> Sha256Digest:
    return sha256(label.encode("utf-8")).hexdigest()


def _archive_member(name: NonblankText) -> G2ArchiveMember:
    return G2ArchiveMember(
        name=name,
        shape=(3, 32, 32, 32),
        dtype="<c16",
        layout="component,kx_index,ky_index,kz_index",
        index_order="numpy_fftfreq",
        byte_sha256=_digest(name),
    )


def _archive_with_actual_digest(
    evidence: G2ArchiveEvidence,
    path: TemporaryDirectory,
) -> G2ArchiveEvidence:
    evidence_data = evidence.model_dump()
    evidence_data["sha256"] = g2_runner.sha256_file(path)
    return G2ArchiveEvidence.model_validate(evidence_data, strict=True)


def _synthetic_process(checkpoint: ArtifactPath) -> G2ProcessEvidence:
    return G2ProcessEvidence(
        working_directory="/tmp/g2-test",
        python_executable="/usr/bin/python",
        original_argv=(
            "/usr/bin/python",
            "-m",
            g2_runner.G2_MODULE_NAME,
            "--output-directory",
            checkpoint,
        ),
        process_argv=(
            "/tmp/g2-test/g2_gradient_oracle.py",
            "--output-directory",
            checkpoint,
        ),
        uv_executable="/usr/bin/uv",
        uv_run_recursion_depth="1",
    )


def _retained_attempt_marker(repository_root: TemporaryDirectory) -> G2AttemptMarker:
    marker_path = repository_root.joinpath(*Path(g2_models.G2_ATTEMPT_MARKER_PATH).parts)
    return G2AttemptMarker.model_validate_json(
        marker_path.read_text(encoding="utf-8"),
        strict=True,
    )


def _synthetic_scientific_evidence() -> g2_runner._G2ScientificEvidence:
    fixtures = (
        G2FixtureEvidence.from_values("unit_shear", 0.25, np.pi**2, np.pi**2),
        G2FixtureEvidence.from_values("nonlinear_rank_three", 1.0, 100.0, 100.0),
    )
    structures = tuple(
        G2StructuralEvidence.from_values(
            name,
            1.0,
            G2StructuralMeasurements(
                divergence_numerator_norm=0.0,
                divergence_denominator_norm=1.0,
                divergence_relative_error=0.0,
                hermitian_relative_error=0.0,
                zero_mean_maximum=0.0,
                outside_mask_maximum=0.0,
                zero_mean_exact=True,
                outside_mask_exact=True,
            ),
        )
        for name in (*G2_FIXTURE_MEMBER_NAMES, *G2_TERMINAL_MEMBER_NAMES)
    )
    sweep = tuple(G2EpsilonJvpEvidence.from_error(epsilon, 0.0) for epsilon in G2_EPSILONS)
    derivatives = tuple(
        G2SignedDerivativeEvidence.from_values(
            epsilon,
            100.0 - 2.0 * epsilon,
            100.0 + 2.0 * epsilon,
            2.0,
            100.0,
        )
        for epsilon in G2_EPSILONS
    )
    return g2_runner._G2ScientificEvidence(
        fixtures=fixtures,
        structures=structures,
        exact_refinements=(
            G2ExactReferenceEvidence.from_errors(G2TangentQuantity.STATE, (0.0, 0.0, 0.0)),
            G2ExactReferenceEvidence.from_errors(
                G2TangentQuantity.TANGENT,
                (0.0, 0.0, 0.0),
            ),
        ),
        nonlinear_refinements=(
            G2TerminalDifferenceEvidence.from_differences(
                G2TangentQuantity.STATE,
                (1.6e-7, 1.0e-8),
            ),
            G2TerminalDifferenceEvidence.from_differences(
                G2TangentQuantity.TANGENT,
                (1.6e-7, 1.0e-8),
            ),
        ),
        nonlinear_jvp=G2NonlinearJvpEvidence.from_errors(
            0.0,
            (sweep[0], sweep[1], sweep[2], sweep[3], sweep[4]),
        ),
        derivatives=(
            derivatives[0],
            derivatives[1],
            derivatives[2],
            derivatives[3],
            derivatives[4],
        ),
        identities=(
            G2DerivativeIdentityEvidence.from_pairings(
                "unit_shear",
                g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
                g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
                -g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
            ),
            G2DerivativeIdentityEvidence.from_pairings(
                "nonlinear_rank_three",
                2.0,
                2.0,
                -2.0,
            ),
        ),
    )


def _synthetic_report(
    checkpoint: ArtifactPath,
    scientific_evidence: g2_runner._G2ScientificEvidence | None = None,
) -> G2GradientOracleReport:
    scientific = scientific_evidence or _synthetic_scientific_evidence()
    fixture_archive = G2ArchiveEvidence(
        role="fixtures",
        path=f"{checkpoint}/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        archive_format="npz-stored-deterministic",
        sha256=_digest("fixtures"),
        members=tuple(_archive_member(name) for name in G2_FIXTURE_MEMBER_NAMES),
    )
    terminal_archive = G2ArchiveEvidence(
        role="terminals",
        path=f"{checkpoint}/{g2_runner.TERMINAL_ARCHIVE_FILENAME}",
        archive_format="npz-stored-deterministic",
        sha256=_digest("terminals"),
        members=tuple(_archive_member(name) for name in G2_TERMINAL_MEMBER_NAMES),
    )
    closure = []
    lock_by_path = {path: digest for _, path, digest in G2_SOURCE_LOCKS}
    lock_by_path.update(dict(g2_models.G2_RUNTIME_SOURCE_LOCKS))
    for path in G2_SOURCE_CLOSURE_PATHS:
        locked_digest = lock_by_path.get(path, _digest(path))
        closure.append(G2FileDigest(path=path, sha256=locked_digest))
    archive_artifacts = (
        G2SupportArtifact(
            role="fixtures",
            path=fixture_archive.path,
            sha256=fixture_archive.sha256,
        ),
        G2SupportArtifact(
            role="terminals",
            path=terminal_archive.path,
            sha256=terminal_archive.sha256,
        ),
    )
    marker_status = G2GitStatusSnapshot.from_porcelain_v1_z(
        f"?? {g2_models.G2_ATTEMPT_MARKER_PATH}\0"
    )
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision="0" * 40,
        branch_or_detached="test",
        tags=(),
        git_status=marker_status,
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH,),
        source_closure=tuple(closure),
    )
    sources = (
        G2SourceLock(
            source_id=G2_SOURCE_LOCKS[0][0],
            path=G2_SOURCE_LOCKS[0][1],
            sha256=G2_SOURCE_LOCKS[0][2],
        ),
        G2SourceLock(
            source_id=G2_SOURCE_LOCKS[1][0],
            path=G2_SOURCE_LOCKS[1][1],
            sha256=G2_SOURCE_LOCKS[1][2],
        ),
    )
    archives = (fixture_archive, terminal_archive)
    verdict = g2_runner._derive_verdict(
        scientific,
        snapshot,
        archives,
        sources,
        archive_artifacts,
    )
    artifacts = (
        G2SupportArtifact(
            role="attempt_marker",
            path=g2_models.G2_ATTEMPT_MARKER_PATH,
            sha256=_digest("attempt marker"),
        ),
        G2SupportArtifact(
            role="config",
            path=f"{checkpoint}/{g2_runner.CONFIG_FILENAME}",
            sha256=_digest("config"),
        ),
        archive_artifacts[0],
        G2SupportArtifact(
            role="ledger",
            path=f"{checkpoint}/{g2_runner.LEDGER_FILENAME}",
            sha256=_digest("ledger"),
        ),
        archive_artifacts[1],
    )
    provenance = g2_runner._build_provenance(
        g2_runner._G2ProvenanceInput(
            preflight=snapshot,
            prepublication=snapshot,
            checkpoint=checkpoint,
            staging=f"{checkpoint}-staging",
            timestamp=datetime(2026, 9, 2, tzinfo=UTC),
            artifacts=artifacts,
            process=_synthetic_process(checkpoint),
        )
    )
    payload = G2GradientOraclePayload(
        scope=g2_runner._scope(),
        config=g2_runner.frozen_g2_gradient_oracle_config(),
        sources=sources,
        archives=archives,
        fixtures=scientific.fixtures,
        structures=scientific.structures,
        exact_refinements=scientific.exact_refinements,
        nonlinear_refinements=scientific.nonlinear_refinements,
        nonlinear_jvp=scientific.nonlinear_jvp,
        derivatives=scientific.derivatives,
        identities=scientific.identities,
        verdict=verdict,
        provenance=provenance,
    )
    return G2GradientOracleReport(
        schema_version="g2-gradient-oracle-report-v3",
        status=G2RunStatus.PASSED if verdict.passed else G2RunStatus.FAILED,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )


def _synthetic_failed_report(checkpoint: ArtifactPath) -> G2GradientOracleReport:
    scientific = _synthetic_scientific_evidence()
    failed_primary = G2SignedDerivativeEvidence.from_values(
        g2_models.G2_PRIMARY_EPSILON,
        100.0,
        100.0,
        2.0,
        100.0,
    )
    failed_evidence = g2_runner._G2ScientificEvidence(
        fixtures=scientific.fixtures,
        structures=scientific.structures,
        exact_refinements=scientific.exact_refinements,
        nonlinear_refinements=scientific.nonlinear_refinements,
        nonlinear_jvp=scientific.nonlinear_jvp,
        derivatives=(
            scientific.derivatives[0],
            scientific.derivatives[1],
            failed_primary,
            scientific.derivatives[3],
            scientific.derivatives[4],
        ),
        identities=scientific.identities,
    )
    return _synthetic_report(checkpoint, failed_evidence)


def _retained_report(
    repository_root: TemporaryDirectory,
    checkpoint: ArtifactPath,
    exact_terminal_replay: GatePassedFlag = False,
) -> G2GradientOracleReport:
    for path in G2_SOURCE_CLOSURE_PATHS:
        source = PROJECT_ROOT.joinpath(*Path(path).parts)
        retained = repository_root.joinpath(*Path(path).parts)
        retained.parent.mkdir(parents=True, exist_ok=True)
        retained.write_bytes(source.read_bytes())
    closure = tuple(
        G2FileDigest(
            path=path,
            sha256=g2_runner.sha256_file(repository_root.joinpath(*Path(path).parts)),
        )
        for path in G2_SOURCE_CLOSURE_PATHS
    )
    started_at = datetime(2026, 9, 2, tzinfo=UTC)
    marker = g2_runner._build_attempt_marker(
        checkpoint,
        started_at,
        _synthetic_process(checkpoint),
    )
    marker_path = repository_root.joinpath(*Path(g2_models.G2_ATTEMPT_MARKER_PATH).parts)
    marker_path.parent.mkdir(parents=True, exist_ok=True)
    marker_artifact = g2_runner.create_g2_attempt_marker(marker_path, marker)
    checkpoint_directory = repository_root.joinpath(*Path(checkpoint).parts)
    checkpoint_directory.mkdir(parents=True)
    config = g2_runner.frozen_g2_gradient_oracle_config()
    config_path = checkpoint_directory / g2_runner.CONFIG_FILENAME
    g2_runner._write_text_file(config_path, config.model_dump_json(indent=2) + "\n")
    fixture_members = g2_runner.build_g2_fixture_members(config)
    if exact_terminal_replay:
        terminal_members = g2_runner.build_g2_terminal_members(config, fixture_members)
    else:
        zero_field = np.zeros((3, 32, 32, 32), dtype="<c16")
        terminal_members = tuple((name, zero_field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)
    fixture_archive = g2_runner.write_canonical_g2_archive(
        checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME,
        "fixtures",
        f"{checkpoint}/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        fixture_members,
    )
    terminal_archive = g2_runner.write_canonical_g2_archive(
        checkpoint_directory / g2_runner.TERMINAL_ARCHIVE_FILENAME,
        "terminals",
        f"{checkpoint}/{g2_runner.TERMINAL_ARCHIVE_FILENAME}",
        terminal_members,
    )
    scientific = g2_runner.build_g2_scientific_evidence(
        config,
        fixture_members,
        terminal_members,
    )
    marker_status = G2GitStatusSnapshot.from_porcelain_v1_z(
        f"?? {g2_models.G2_ATTEMPT_MARKER_PATH}\0"
    )
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision="0" * 40,
        branch_or_detached="test",
        tags=(),
        git_status=marker_status,
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH,),
        source_closure=closure,
    )
    sources = g2_runner._sources()
    archives = (fixture_archive, terminal_archive)
    archive_artifacts = (
        G2SupportArtifact(
            role="fixtures",
            path=fixture_archive.path,
            sha256=fixture_archive.sha256,
        ),
        G2SupportArtifact(
            role="terminals",
            path=terminal_archive.path,
            sha256=terminal_archive.sha256,
        ),
    )
    verdict = g2_runner._derive_verdict(
        scientific,
        snapshot,
        archives,
        sources,
        archive_artifacts,
    )
    status = G2RunStatus.PASSED if verdict.passed else G2RunStatus.FAILED
    ledger_path = checkpoint_directory / g2_runner.LEDGER_FILENAME
    g2_runner._write_ledger(
        ledger_path,
        g2_runner.build_g2_ledger_document(scientific, verdict, status),
    )
    artifacts = (
        marker_artifact,
        G2SupportArtifact(
            role="config",
            path=f"{checkpoint}/{g2_runner.CONFIG_FILENAME}",
            sha256=g2_runner.sha256_file(config_path),
        ),
        archive_artifacts[0],
        G2SupportArtifact(
            role="ledger",
            path=f"{checkpoint}/{g2_runner.LEDGER_FILENAME}",
            sha256=g2_runner.sha256_file(ledger_path),
        ),
        archive_artifacts[1],
    )
    provenance = g2_runner._build_provenance(
        g2_runner._G2ProvenanceInput(
            preflight=snapshot,
            prepublication=snapshot,
            checkpoint=checkpoint,
            staging=f"{checkpoint}-staging",
            timestamp=started_at,
            artifacts=artifacts,
            process=_synthetic_process(checkpoint),
        )
    )
    payload = G2GradientOraclePayload(
        scope=g2_runner._scope(),
        config=config,
        sources=sources,
        archives=archives,
        fixtures=scientific.fixtures,
        structures=scientific.structures,
        exact_refinements=scientific.exact_refinements,
        nonlinear_refinements=scientific.nonlinear_refinements,
        nonlinear_jvp=scientific.nonlinear_jvp,
        derivatives=scientific.derivatives,
        identities=scientific.identities,
        verdict=verdict,
        provenance=provenance,
    )
    report = G2GradientOracleReport(
        schema_version="g2-gradient-oracle-report-v3",
        status=status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )
    report_path = checkpoint_directory / g2_runner.REPORT_FILENAME
    g2_runner._write_text_file(report_path, report.model_dump_json(indent=2) + "\n")
    return G2GradientOracleReport.model_validate_json(
        report_path.read_text(encoding="utf-8"),
        strict=True,
    )


def _replace_retained_archive(
    report: G2GradientOracleReport,
    checkpoint_directory: TemporaryDirectory,
    archive_members: g2_runner.G2FieldMembers,
    archive_role: Literal["fixtures", "terminals"],
) -> G2GradientOracleReport:
    archive_index = 0 if archive_role == "fixtures" else 1
    archive_filename = (
        g2_runner.FIXTURE_ARCHIVE_FILENAME
        if archive_role == "fixtures"
        else g2_runner.TERMINAL_ARCHIVE_FILENAME
    )
    archive_path = checkpoint_directory / archive_filename
    archive_path.unlink()
    archive = g2_runner.write_canonical_g2_archive(
        archive_path,
        archive_role,
        report.payload.archives[archive_index].path,
        archive_members,
    )
    payload_data = report.payload.model_dump()
    archives = list(payload_data["archives"])
    archives[archive_index] = archive.model_dump()
    payload_data["archives"] = tuple(archives)
    artifacts = list(payload_data["provenance"]["artifacts"])
    for artifact in artifacts:
        if artifact["role"] == archive_role:
            artifact["sha256"] = archive.sha256
    payload_data["provenance"]["artifacts"] = tuple(artifacts)
    payload = G2GradientOraclePayload.model_validate(payload_data, strict=True)
    return G2GradientOracleReport(
        schema_version="g2-gradient-oracle-report-v3",
        status=report.status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )


def _replace_retained_fixture_archive(
    report: G2GradientOracleReport,
    checkpoint_directory: TemporaryDirectory,
    fixture_members: g2_runner.G2FieldMembers,
) -> G2GradientOracleReport:
    return _replace_retained_archive(
        report,
        checkpoint_directory,
        fixture_members,
        "fixtures",
    )


def _replace_retained_terminal_archive(
    report: G2GradientOracleReport,
    checkpoint_directory: TemporaryDirectory,
    terminal_members: g2_runner.G2FieldMembers,
) -> G2GradientOracleReport:
    return _replace_retained_archive(
        report,
        checkpoint_directory,
        terminal_members,
        "terminals",
    )


def _fixed_step_config() -> models.FixedStepIntegrationConfig:
    return models.FixedStepIntegrationConfig(
        grid_size=32,
        viscosity=0.01,
        side_length=1.0,
        seed=0,
        active_bandwidth=None,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
        final_time=0.02,
        time_step=5.0e-4,
        step_count=40,
    )


def _transverse_divergence_sentinel(
    operators: SpectralOperators,
) -> FourierVelocityField:
    field = np.zeros(operators.velocity_shape, dtype=np.complex128)
    field[0, 0, 1, 0] = 1.0
    field[0, 0, -1, 0] = 1.0
    field[1, 0, 1, 0] = 1.0e-14
    field[1, 0, -1, 0] = 1.0e-14
    return field


def test_primary_source_snapshots_are_exact_and_mutation_sensitive() -> None:
    for relative_path, expected_digest in SOURCE_LOCKS.items():
        content = (PROJECT_ROOT / relative_path).read_bytes()

        assert sha256(content).hexdigest() == expected_digest

        mutated = bytearray(content)
        mutated[len(mutated) // 2] ^= 1
        assert sha256(mutated).hexdigest() != expected_digest


def test_gate_8a_v3_source_closure_and_immutable_runtime_locks_are_exact() -> None:
    expected_closure = (
        "private-plans/g2-gradient-oracle-gate-v2.md",
        "private-plans/g2-gradient-oracle-gate-v3.md",
        "private-plans/g2-gradient-oracle-gate.md",
        "README.md",
        "pyproject.toml",
        "research/g2-gate8a-v1-preproduction-no-go.md",
        "research/g2-gate8a-v2-production-invalid.md",
        "research/g2-primary-source-audit.md",
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-config.json",
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-ledger.md",
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-config.json",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-fixtures.npz",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-ledger.md",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-report.json",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-terminals.npz",
        "sources/README.md",
        "sources/arXiv-1605.05742-ayala-protas-2017.tex",
        "sources/arXiv-1909.00041-kang-yun-protas-2020.tex",
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/_numerical_bootstrap.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/experiments/__init__.py",
        "src/ns_persistence/experiments/g2_gradient_oracle.py",
        "src/ns_persistence/g2_models.py",
        "src/ns_persistence/lattice.py",
        "src/ns_persistence/mode_networks.py",
        "src/ns_persistence/models.py",
        "src/ns_persistence/optimizers.py",
        "src/ns_persistence/spectral.py",
        "src/ns_persistence/time_integration.py",
        "src/ns_persistence/triads.py",
        "src/ns_persistence/types.py",
        "uv.lock",
    )
    expected_runtime_locks = (
        (
            "private-plans/g2-gradient-oracle-gate-v2.md",
            "9887ae62e92d568b28f0f7c29531f20ab763703a787884d6fb04d3fbeee628a2",
        ),
        (
            "private-plans/g2-gradient-oracle-gate-v3.md",
            "f63e8e65f5c6e37c91695fb5574cebc44f2d9d921d73fcecba273d3275610bb3",
        ),
        (
            "private-plans/g2-gradient-oracle-gate.md",
            "4245db8c4ed2a36692bbd9b56ad1316eaee4c95eece10793bd13ac44bb3aa686",
        ),
        (
            "research/g2-gate8a-v1-preproduction-no-go.md",
            "514d38c1d38dd53887879786634bdd8346730ff1ffbb903b7590005fe8042cf5",
        ),
        (
            "research/g2-gate8a-v2-production-invalid.md",
            "afdd08b4f63c4f78a20d30703b4de9e70e6c61de18f11758ab6b3187d041b0e1",
        ),
        (
            "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-config.json",
            "0b977b24a000d8b4560c63f08be604ac0a48125d214fe90451044fe88255de6f",
        ),
        (
            "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-ledger.md",
            "c1223928ae28824a54ec5ec7fe5757af784b4b0c4dca41ddaee124a54ea35ee8",
        ),
        (
            "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
            "6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf",
        ),
        (
            "research/runs/g2-gradient-oracle/g2-gradient-oracle-config.json",
            "3f43c6049a7fff431939441ed1a6678917e2d1b828608db88dc07cbf4c0c36f4",
        ),
        (
            "research/runs/g2-gradient-oracle/g2-gradient-oracle-fixtures.npz",
            "0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb",
        ),
        (
            "research/runs/g2-gradient-oracle/g2-gradient-oracle-ledger.md",
            "c436dbe0b71eae9f9103924937643fd6b23b6b615f91dce8f50b088e1ec3c3f4",
        ),
        (
            "research/runs/g2-gradient-oracle/g2-gradient-oracle-report.json",
            "b8ef1c1a286cb5cfb1545241934ba0fad9f7564a6fc95ec3a6c96fa4d6aa33b9",
        ),
        (
            "research/runs/g2-gradient-oracle/g2-gradient-oracle-terminals.npz",
            "0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081",
        ),
        (
            "uv.lock",
            "0229285d7deb169b11dfc5482121f143ee9f39abc6b7f47c94cf80866b3f5492",
        ),
    )

    assert G2_SOURCE_CLOSURE_PATHS == expected_closure
    assert G2_SOURCE_CLOSURE_PATHS == tuple(sorted(G2_SOURCE_CLOSURE_PATHS))
    assert g2_models.G2_RUNTIME_SOURCE_LOCKS == expected_runtime_locks


def test_primary_source_audit_is_line_indexed_and_labels_derivations() -> None:
    audit = (PROJECT_ROOT / "research/g2-primary-source-audit.md").read_text()

    assert "Kang--Yun--Protas lines 571--604" in audit
    assert "Kang--Yun--Protas lines 805--814" in audit
    assert "Kang--Yun--Protas lines 911--920 and 960--970" in audit
    assert "Ayala--Protas lines 1055--1069" in audit
    assert "Repository derivation" in audit
    assert "not an author statement" in audit


def test_fixed_step_config_accepts_unit_box_and_exact_schedule() -> None:
    config = _fixed_step_config()

    assert config.side_length == 1.0
    assert config.final_time == 0.02
    assert models.FIXED_STEP_SCHEDULE_ULP_FACTOR == 32.0


def test_fixed_step_config_enforces_exact_32_ulp_schedule_rule() -> None:
    payload = _fixed_step_config().model_dump()
    expected_final_time = 40 * 5.0e-4
    tolerance = (
        models.FIXED_STEP_SCHEDULE_ULP_FACTOR * float_info.epsilon * max(0.02, expected_final_time)
    )

    accepted = payload.copy()
    accepted["final_time"] = expected_final_time + 0.5 * tolerance
    rejected = payload.copy()
    rejected["final_time"] = expected_final_time + 2.0 * tolerance

    assert models.FixedStepIntegrationConfig.model_validate(accepted, strict=True).final_time > 0.0
    with pytest.raises(ValidationError, match="fixed-step final time"):
        models.FixedStepIntegrationConfig.model_validate(rejected, strict=True)


def test_fixed_step_config_rejects_unknown_and_bool_numeric_inputs() -> None:
    unknown_payload = _fixed_step_config().model_dump()
    unknown_payload["unknown_gate"] = True
    bool_payload = _fixed_step_config().model_dump()
    bool_payload["step_count"] = True

    with pytest.raises(ValidationError, match="extra_forbidden"):
        models.FixedStepIntegrationConfig.model_validate(unknown_payload, strict=True)
    with pytest.raises(ValidationError, match="int_type"):
        models.FixedStepIntegrationConfig.model_validate(bool_payload, strict=True)


def test_g1_config_retains_its_frozen_fields_after_base_extraction() -> None:
    assert set(models.G1IntegrationConfig.model_fields) == {
        "grid_size",
        "viscosity",
        "side_length",
        "seed",
        "active_bandwidth",
        "absolute_tolerance",
        "relative_tolerance",
        "final_time",
        "time_step",
        "step_count",
        "run_id",
        "run_kind",
        "saved_prefix_stride",
        "archive_replay_relative_tolerance",
        "archive_invariant_replay_epsilon_factor",
    }


def test_gate_8a_semantic_types_are_importable() -> None:
    aliases = (
        types.DerivativeMagnitude,
        types.DerivativeRelativeError,
        types.FiniteDifferenceEpsilon,
        types.G2FixtureId,
        types.G2RunId,
        types.G2SourceId,
        types.NumericalMargin,
    )
    seams = (
        types.FourierTangentOperator,
        types.StateTangentPair,
        types.StateTangentStagePairs,
        types.StateTangentIntegrationStepFields,
    )

    assert all(alias is not None for alias in aliases)
    assert all(seam is not None for seam in seams)
    assert types.G2RunStatus.INFRASTRUCTURE_FAILURE.value == "infrastructure_failure"
    assert types.G2TangentQuantity.TANGENT.value == "tangent"


def test_frozen_gate_8a_config_round_trips_strictly() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()

    assert config.schema_version == "g2-gradient-oracle-config-v3"
    assert (
        G2GradientOracleConfig.model_validate_json(config.model_dump_json(), strict=True) == config
    )


def test_gate_8a_v3_schema_and_file_identities_are_exclusive() -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _synthetic_report(checkpoint)
    marker = g2_runner._build_attempt_marker(
        checkpoint,
        datetime(2026, 9, 2, tzinfo=UTC),
        _synthetic_process(checkpoint),
    )
    ledger = g2_runner.build_g2_ledger_document(
        _synthetic_scientific_evidence(),
        report.payload.verdict,
        report.status,
    )

    assert G2GradientOracleConfig.model_json_schema()["properties"]["schema_version"]["const"] == (
        "g2-gradient-oracle-config-v3"
    )
    assert G2GradientOracleReport.model_json_schema()["properties"]["schema_version"]["const"] == (
        "g2-gradient-oracle-report-v3"
    )
    assert G2LedgerDocument.model_json_schema()["properties"]["schema_version"]["const"] == (
        "g2-gradient-oracle-ledger-v3"
    )
    assert G2AttemptMarker.model_json_schema()["properties"]["schema_version"]["const"] == (
        "g2-gradient-oracle-attempt-v3"
    )
    assert marker.run_id == "g2-gradient-oracle-v3"
    assert ledger.schema_version == "g2-gradient-oracle-ledger-v3"
    assert checkpoint == "research/runs/g2-gradient-oracle-v3"
    assert g2_models.G2_ATTEMPT_MARKER_PATH == ("research/runs/g2-gradient-oracle-v3-attempt.json")
    assert (
        g2_runner.CONFIG_FILENAME,
        g2_runner.FIXTURE_ARCHIVE_FILENAME,
        g2_runner.TERMINAL_ARCHIVE_FILENAME,
        g2_runner.LEDGER_FILENAME,
        g2_runner.REPORT_FILENAME,
    ) == (
        "g2-gradient-oracle-v3-config.json",
        "g2-gradient-oracle-v3-fixtures.npz",
        "g2-gradient-oracle-v3-terminals.npz",
        "g2-gradient-oracle-v3-ledger.md",
        "g2-gradient-oracle-v3-report.json",
    )


@pytest.mark.parametrize("retired_version", ("v1", "v2"))
def test_gate_8a_v3_ledger_and_attempt_reject_retired_identities(
    retired_version: NonblankText,
) -> None:
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    ledger = g2_runner.build_g2_ledger_document(
        _synthetic_scientific_evidence(),
        report.payload.verdict,
        report.status,
    )
    ledger_data = ledger.model_dump()
    ledger_data["schema_version"] = f"g2-gradient-oracle-ledger-{retired_version}"
    with pytest.raises(ValidationError, match="literal_error"):
        G2LedgerDocument.model_validate(ledger_data, strict=True)

    marker = g2_runner._build_attempt_marker(
        g2_runner.G2_CANONICAL_CHECKPOINT,
        datetime(2026, 9, 2, tzinfo=UTC),
        _synthetic_process(g2_runner.G2_CANONICAL_CHECKPOINT),
    )
    marker_data = marker.model_dump()
    marker_data["schema_version"] = f"g2-gradient-oracle-attempt-{retired_version}"
    with pytest.raises(ValidationError, match="literal_error"):
        G2AttemptMarker.model_validate(marker_data, strict=True)


def test_frozen_gate_8a_config_rejects_schedule_epsilon_and_threshold_drift() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()

    schedule_data = config.model_dump()
    schedule_data["integrations"][0]["step_count"] = 41
    with pytest.raises(ValidationError, match="fixed-step final time"):
        G2GradientOracleConfig.model_validate(schedule_data, strict=True)

    epsilon_data = config.model_dump()
    epsilon_data["finite_difference_epsilons"] = (*G2_EPSILONS[:-1], 2.0e-5)
    with pytest.raises(ValidationError, match="epsilon schedule"):
        G2GradientOracleConfig.model_validate(epsilon_data, strict=True)

    threshold_data = config.model_dump()
    threshold_data["primary_derivative_tolerance"] = 2.0e-6
    with pytest.raises(ValidationError, match="thresholds"):
        G2GradientOracleConfig.model_validate(threshold_data, strict=True)


@pytest.mark.parametrize("retired_version", ("v1", "v2"))
def test_gate_8a_v3_rejects_retired_schema_identities(retired_version: NonblankText) -> None:
    config_data = g2_runner.frozen_g2_gradient_oracle_config().model_dump()
    config_data["schema_version"] = f"g2-gradient-oracle-config-{retired_version}"
    with pytest.raises(ValidationError, match="literal_error"):
        G2GradientOracleConfig.model_validate(config_data, strict=True)

    report_data = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT).model_dump()
    report_data["schema_version"] = f"g2-gradient-oracle-report-{retired_version}"
    with pytest.raises(ValidationError, match="literal_error"):
        G2GradientOracleReport.model_validate(report_data, strict=True)


def test_gate_8a_production_invocation_requires_observed_uv_module_command(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(
        sys,
        "orig_argv",
        [
            sys.executable,
            "-m",
            g2_runner.G2_MODULE_NAME,
            "--output-directory",
            g2_runner.G2_CANONICAL_CHECKPOINT,
        ],
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(Path(g2_runner.__file__).resolve()),
            "--output-directory",
            g2_runner.G2_CANONICAL_CHECKPOINT,
        ],
    )
    monkeypatch.setenv("UV", "/usr/bin/uv")
    monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", "1")

    process = g2_runner._observed_process()
    assert g2_runner.require_frozen_g2_invocation(
        Path(g2_runner.G2_CANONICAL_CHECKPOINT),
        process,
    )
    for retired_checkpoint in (
        Path("research/runs/g2-gradient-oracle"),
        Path("research/runs/g2-gradient-oracle-v2"),
    ):
        with pytest.raises(RuntimeError, match="production invocation"):
            g2_runner.require_frozen_g2_invocation(retired_checkpoint, process)

    monkeypatch.setenv("UV_RUN_RECURSION_DEPTH", "2")
    with pytest.raises(RuntimeError, match="launcher observation"):
        g2_runner._observed_process()


def test_gate_8a_fixture_and_spatial_jvp_controls_are_nonvacuous() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    fixture_members = g2_runner.build_g2_fixture_members(config)
    fixtures = dict(fixture_members)
    operators = SpectralOperators(config.integrations[-1])
    evidence = g2_runner._jvp_evidence(
        operators,
        fixtures["nonlinear_initial_hat"],
        fixtures["nonlinear_direction_hat"],
    )

    assert tuple(name for name, _ in fixture_members) == G2_FIXTURE_MEMBER_NAMES
    assert g2_runner._kinetic_energy(operators, fixtures["shear_initial_hat"]) == pytest.approx(
        0.25,
        rel=1.0e-14,
    )
    assert g2_runner._enstrophy(operators, fixtures["shear_initial_hat"]) == pytest.approx(
        np.pi**2,
        rel=1.0e-14,
    )
    assert g2_runner._enstrophy(
        operators,
        fixtures["nonlinear_initial_hat"],
    ) == pytest.approx(100.0, rel=1.0e-14)
    assert evidence.passed


def test_gate_8a_registered_divergence_sentinel_has_frozen_raw_corner_margin() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    operators = SpectralOperators(config.integrations[-1])
    field = _transverse_divergence_sentinel(operators)

    evidence = g2_runner._structural_evidence(operators, "transverse_sentinel", field)

    assert evidence.divergence_numerator_norm == pytest.approx(
        8.885765876316732e-14,
        rel=1.0e-15,
    )
    assert evidence.divergence_denominator_norm == pytest.approx(
        8.885765876316732,
        rel=1.0e-15,
    )
    assert evidence.divergence_relative_error == pytest.approx(1.0e-14, rel=1.0e-15)
    assert evidence.gate_margin == pytest.approx(9.799999999999999e-13, rel=1.0e-15)
    assert evidence.passed


def test_gate_8a_diagonal_denominator_mutant_fails_registered_structural_gate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    operators = SpectralOperators(config.integrations[-1])
    field = _transverse_divergence_sentinel(operators)
    numerator, registered_denominator = operators.registered_divergence_norms(field)
    diagonal_denominator = float(np.linalg.norm(operators.wave_numbers * field))

    monkeypatch.setattr(
        operators,
        "registered_divergence_norms",
        lambda active_field: (numerator, diagonal_denominator),
    )
    mutated = g2_runner._structural_evidence(operators, "diagonal_mutant", field)

    assert registered_denominator > diagonal_denominator
    assert numerator / diagonal_denominator == pytest.approx(1.0, rel=1.0e-15)
    assert not mutated.passed


@pytest.mark.parametrize(
    "asserted_field",
    (
        "divergence_numerator_norm",
        "divergence_denominator_norm",
        "divergence_relative_error",
        "gate_margin",
        "passed",
    ),
)
def test_gate_8a_structural_model_reconstructs_every_divergence_field(
    asserted_field: NonblankText,
) -> None:
    operators = SpectralOperators(g2_runner.frozen_g2_gradient_oracle_config().integrations[-1])
    evidence = g2_runner._structural_evidence(
        operators,
        "transverse_sentinel",
        _transverse_divergence_sentinel(operators),
    )
    mutated = evidence.model_dump()
    recorded = mutated[asserted_field]
    mutated[asserted_field] = not recorded if isinstance(recorded, bool) else recorded * 1.01

    with pytest.raises(ValidationError, match=r"divergence|structural"):
        G2StructuralEvidence.model_validate(mutated, strict=True)


def test_gate_8a_all_real_shear_terminals_use_registered_structural_gate() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    fixture_members = g2_runner.build_g2_fixture_members(config)
    terminal_members = dict(g2_runner.build_g2_terminal_members(config, fixture_members))
    operators = SpectralOperators(config.integrations[-1])
    evidence = tuple(
        g2_runner._structural_evidence(operators, name, terminal_members[name])
        for name in G2_TERMINAL_MEMBER_NAMES
        if name.startswith("shear_")
    )

    assert len(evidence) == 6
    assert all(item.divergence_denominator_norm > 0.0 for item in evidence)
    assert all(item.passed for item in evidence)


def test_gate_8a_finest_step_derivative_and_source_sign_are_executable() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    fixture_members = g2_runner.build_g2_fixture_members(config)
    fixtures = dict(fixture_members)
    finest = config.integrations[-1]
    operators = SpectralOperators(finest)
    initial = fixtures["nonlinear_initial_hat"]
    direction = fixtures["nonlinear_direction_hat"]
    terminal, tangent = g2_runner._integrate_state_and_tangent(finest, initial, direction)
    minus = g2_runner._integrate_state(finest, initial - config.primary_epsilon * direction)
    plus = g2_runner._integrate_state(finest, initial + config.primary_epsilon * direction)
    derivative = G2SignedDerivativeEvidence.from_values(
        config.primary_epsilon,
        g2_runner._enstrophy(operators, minus),
        g2_runner._enstrophy(operators, plus),
        operators.energy_inner_product(
            operators.curl_hat(terminal),
            operators.curl_hat(tangent),
        ),
        g2_runner._enstrophy(operators, terminal),
    )
    identity = g2_runner._identity_evidence(
        operators,
        "nonlinear_rank_three",
        terminal,
        tangent,
    )

    assert derivative.passed
    assert abs(derivative.tangent_derivative) > derivative.minimum_required_magnitude
    assert identity.curl_negative_laplacian_gate_passed
    assert identity.positive_laplacian_gate_passed
    assert identity.rho_minus == pytest.approx(1.0, rel=1.0e-14)
    assert identity.rho_plus == pytest.approx(-1.0, rel=1.0e-14)


def test_gate_8a_unit_shear_exact_decay_and_terminal_derivative() -> None:
    config = g2_runner.frozen_g2_gradient_oracle_config()
    fixture_members = g2_runner.build_g2_fixture_members(config)
    fixtures = dict(fixture_members)
    finest = config.integrations[-1]
    terminal, tangent = g2_runner._integrate_state_and_tangent(
        finest,
        fixtures["shear_initial_hat"],
        fixtures["shear_direction_hat"],
    )
    operators = SpectralOperators(finest)
    expected = exp(-finest.viscosity * tau**2 * finest.final_time) * fixtures["shear_initial_hat"]
    identity = g2_runner._identity_evidence(
        operators,
        "unit_shear",
        terminal,
        tangent,
    )

    np.testing.assert_allclose(terminal, expected, rtol=2.0e-15, atol=2.0e-15)
    np.testing.assert_allclose(tangent, expected, rtol=2.0e-15, atol=2.0e-15)
    assert identity.shear_relative_error is not None
    assert identity.shear_relative_error < 1.0e-12
    assert identity.shear_gate_passed
    assert identity.curl_negative_laplacian_gate_passed
    assert identity.positive_laplacian_gate_passed
    assert identity.positive_laplacian_pairing * identity.curl_pairing < 0.0


def test_gate_8a_models_reject_self_asserted_status_and_arithmetic_drift() -> None:
    scientific = _synthetic_scientific_evidence()
    derivative = scientific.derivatives[2]

    derivative_data = derivative.model_dump()
    derivative_data["centered_derivative"] *= -1.0
    with pytest.raises(ValidationError, match="arithmetic"):
        G2SignedDerivativeEvidence.model_validate(derivative_data, strict=True)

    status_data = scientific.nonlinear_refinements[0].model_dump()
    status_data["passed"] = False
    with pytest.raises(ValidationError, match="decision"):
        G2TerminalDifferenceEvidence.model_validate(status_data, strict=True)

    identity_data = scientific.identities[0].model_dump()
    identity_data["positive_laplacian_pairing"] = 2.0
    with pytest.raises(ValidationError, match="arithmetic"):
        G2DerivativeIdentityEvidence.model_validate(identity_data, strict=True)

    moved_shear_data = scientific.identities[0].model_dump()
    for field_name in (
        "curl_pairing",
        "negative_laplacian_pairing",
        "positive_laplacian_pairing",
        "expected_shear_derivative",
    ):
        moved_shear_data[field_name] *= 2.0
    with pytest.raises(ValidationError, match="frozen shear derivative"):
        G2DerivativeIdentityEvidence.model_validate(moved_shear_data, strict=True)


def test_gate_8a_tolerance_exchange_restores_v1_false_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        g2_models,
        "G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS",
        g2_models.G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE,
    )
    shear_fixture = G2FixtureEvidence.from_values(
        "unit_shear",
        0.25,
        np.pi**2,
        np.pi**2,
    )
    nominal_relative_errors = (6.000151e-7, 9.99979e-7)
    tangent_derivative = 2.0
    derivatives = tuple(
        G2SignedDerivativeEvidence.from_values(
            1.0e-4,
            100.0,
            100.0 + 2.0e-4 * tangent_derivative / (1.0 - nominal_relative_error),
            tangent_derivative,
            100.0,
        )
        for nominal_relative_error in nominal_relative_errors
    )
    identity = G2DerivativeIdentityEvidence.from_pairings(
        "nonlinear_rank_three",
        2.0,
        2.0,
        -2.0,
    )

    assert shear_fixture.kinetic_energy_relative_error == 0.0
    assert not shear_fixture.passed
    for derivative, nominal_relative_error in zip(
        derivatives,
        nominal_relative_errors,
        strict=True,
    ):
        assert derivative.relative_error == pytest.approx(nominal_relative_error, rel=1.0e-4)
        assert not derivative.passed
    assert identity.rho_minus == 1.0
    assert not identity.passed


def test_gate_8a_v2_exact_controls_have_positive_full_corner_margins() -> None:
    shear_fixture = G2FixtureEvidence.from_values(
        "unit_shear",
        0.25,
        np.pi**2,
        np.pi**2,
    )
    identity = G2DerivativeIdentityEvidence.from_pairings(
        "unit_shear",
        g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
        g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
        -g2_models.G2_EXPECTED_SHEAR_DERIVATIVE,
    )

    assert shear_fixture.passed
    assert shear_fixture.gate_margin > 0.0
    assert identity.shear_gate_passed
    assert identity.curl_negative_laplacian_gate_passed
    assert identity.positive_laplacian_gate_passed
    assert identity.gate_margin > 0.0


def test_gate_8a_semantic_replay_tolerance_is_not_the_raw_interval_radius(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    left = 1.0
    right = 1.0 + 5.0e-13

    assert g2_runner._semantic_match(left, right)
    monkeypatch.setattr(
        g2_runner,
        "G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE",
        g2_models.G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS,
    )
    assert not g2_runner._semantic_match(left, right)


def test_gate_8a_vacuous_identity_is_a_valid_scientific_failure() -> None:
    identity = G2DerivativeIdentityEvidence.from_pairings(
        "nonlinear_rank_three",
        0.0,
        0.0,
        0.0,
    )

    assert identity.rho_minus is None
    assert identity.rho_plus is None
    assert not identity.passed


def test_gate_8a_signed_derivative_gate_ignores_nonrequired_far_epsilon() -> None:
    derivatives = _synthetic_scientific_evidence().derivatives
    failed_far_derivative = G2SignedDerivativeEvidence.from_values(
        G2_EPSILONS[0],
        100.0,
        100.0,
        2.0,
        100.0,
    )
    with_failed_far = (
        failed_far_derivative,
        derivatives[1],
        derivatives[2],
        derivatives[3],
        derivatives[4],
    )

    assert not failed_far_derivative.passed
    assert required_signed_derivative_gate_margin(with_failed_far) == (
        required_signed_derivative_gate_margin(derivatives)
    )


def test_gate_8a_report_reconstructs_payload_digest_scope_and_verdict() -> None:
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)

    assert report.status is G2RunStatus.PASSED
    assert report.payload.scope.clay_door == "none"
    assert not report.payload.scope.adjoint_certified
    assert not report.payload.scope.optimizer_certified
    assert (
        G2GradientOracleReport.model_validate_json(report.model_dump_json(), strict=True) == report
    )

    digest_data = report.model_dump()
    digest_data["payload_sha256"] = "f" * 64
    with pytest.raises(ValidationError, match="payload digest"):
        G2GradientOracleReport.model_validate(digest_data, strict=True)


def test_gate_8a_ledger_has_independently_frozen_exact_row_ids_and_bytes() -> None:
    expected_row_ids = (
        "fixture:unit_shear",
        "fixture:nonlinear_rank_three",
        "structure:nonlinear_direction_hat",
        "structure:nonlinear_initial_hat",
        "structure:shear_direction_hat",
        "structure:shear_initial_hat",
        "structure:nonlinear_minus_epsilon_1e_3",
        "structure:nonlinear_minus_epsilon_3e_4",
        "structure:nonlinear_minus_epsilon_1e_4",
        "structure:nonlinear_minus_epsilon_3e_5",
        "structure:nonlinear_minus_epsilon_1e_5",
        "structure:nonlinear_plus_epsilon_1e_3",
        "structure:nonlinear_plus_epsilon_3e_4",
        "structure:nonlinear_plus_epsilon_1e_4",
        "structure:nonlinear_plus_epsilon_3e_5",
        "structure:nonlinear_plus_epsilon_1e_5",
        "structure:nonlinear_state_dt_5e_4",
        "structure:nonlinear_state_dt_2p5e_4",
        "structure:nonlinear_state_dt_1p25e_4",
        "structure:nonlinear_tangent_dt_5e_4",
        "structure:nonlinear_tangent_dt_2p5e_4",
        "structure:nonlinear_tangent_dt_1p25e_4",
        "structure:shear_state_dt_5e_4",
        "structure:shear_state_dt_2p5e_4",
        "structure:shear_state_dt_1p25e_4",
        "structure:shear_tangent_dt_5e_4",
        "structure:shear_tangent_dt_2p5e_4",
        "structure:shear_tangent_dt_1p25e_4",
        "refinement:unit_shear:state",
        "refinement:unit_shear:tangent",
        "refinement:nonlinear_rank_three:state",
        "refinement:nonlinear_rank_three:tangent",
        "nonlinear_jvp:polarization",
        "nonlinear_jvp:epsilon:0.001",
        "nonlinear_jvp:epsilon:0.00029999999999999997",
        "nonlinear_jvp:epsilon:0.0001",
        "nonlinear_jvp:epsilon:3.0000000000000001e-05",
        "nonlinear_jvp:epsilon:1.0000000000000001e-05",
        "nonlinear_jvp:aggregate",
        "derivative:0.001",
        "derivative:0.00029999999999999997",
        "derivative:0.0001",
        "derivative:3.0000000000000001e-05",
        "derivative:1.0000000000000001e-05",
        "identity:unit_shear",
        "identity:nonlinear_rank_three",
        "identity:unit_shear:exact",
        "identity:unit_shear:curl_negative_laplacian",
        "identity:nonlinear_rank_three:curl_negative_laplacian",
        "identity:unit_shear:positive_laplacian",
        "identity:nonlinear_rank_three:positive_laplacian",
        "verdict:source_locks",
        "verdict:unit_shear_normalization",
        "verdict:nonlinear_normalization",
        "verdict:structural_invariants",
        "verdict:nonlinear_jvp",
        "verdict:shear_forward",
        "verdict:shear_tangent",
        "verdict:nonlinear_state",
        "verdict:nonlinear_tangent",
        "verdict:primary_derivative",
        "verdict:epsilon_adjacency",
        "verdict:shear_derivative",
        "verdict:curl_negative_laplacian",
        "verdict:positive_laplacian_rejected",
        "verdict:numerical_gate_margins",
        "verdict:archive_links_complete",
        "verdict:passed",
        "report:status",
    )
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    document = g2_runner.build_g2_ledger_document(
        _synthetic_scientific_evidence(),
        report.payload.verdict,
        report.status,
    )
    rendered = g2_runner.render_g2_ledger(document)

    assert tuple(row.row_id for row in document.rows) == expected_row_ids
    assert g2_models.G2_LEDGER_ROW_IDS == expected_row_ids
    assert len(document.rows) == 69
    assert G2LedgerDocument.model_validate_json(document.model_dump_json(), strict=True) == document
    assert rendered.encode("utf-8") == g2_runner.render_g2_ledger(document).encode("utf-8")


@pytest.mark.parametrize("asserted_field", tuple(G2GateVerdict.model_fields))
def test_gate_8a_report_rejects_every_self_asserted_verdict_field(
    asserted_field: NonblankText,
) -> None:
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    document = g2_runner.build_g2_ledger_document(
        _synthetic_scientific_evidence(),
        report.payload.verdict,
        report.status,
    )
    assert (
        G2GradientOracleReport.model_validate_json(
            report.model_dump_json(),
            strict=True,
        )
        == report
    )
    recorded = report.payload.verdict.model_dump()[asserted_field]
    ledger_row_id = f"verdict:{asserted_field}"
    recorded_row = next(row for row in document.rows if row.row_id == ledger_row_id)
    assert recorded_row.value == ("true" if recorded else "false")
    ledger_data = document.model_dump()
    mutated_rows = ledger_data["rows"]
    mutated_row = next(row for row in mutated_rows if row["row_id"] == ledger_row_id)
    mutated_row["value"] = "false" if recorded else "true"
    mutated_document = G2LedgerDocument.model_validate(ledger_data, strict=True)
    assert g2_runner.render_g2_ledger(mutated_document) != g2_runner.render_g2_ledger(document)
    serialized_control = report.payload.model_dump_json()
    assert sha256(serialized_control.encode("utf-8")).hexdigest() == report.payload_sha256
    recorded_json = str(recorded).lower()
    mutated_json = str(not recorded).lower()
    verdict_start = serialized_control.index('"verdict":{')
    verdict_end = serialized_control.index('},"provenance":', verdict_start)
    recorded_field = f'"{asserted_field}":{recorded_json}'
    mutated_field = f'"{asserted_field}":{mutated_json}'
    verdict_json = serialized_control[verdict_start:verdict_end]
    assert verdict_json.count(recorded_field) == 1
    serialized_payload = (
        serialized_control[:verdict_start]
        + verdict_json.replace(recorded_field, mutated_field, 1)
        + serialized_control[verdict_end:]
    )
    assert serialized_payload != serialized_control
    intended_payload = json.loads(serialized_control)
    intended_payload["verdict"][asserted_field] = not recorded
    assert json.loads(serialized_payload) == intended_payload
    mutated_digest = sha256(serialized_payload.encode("utf-8")).hexdigest()
    serialized_report = report.model_dump_json()
    payload_token = f'"payload":{serialized_control}'
    digest_token = f'"payload_sha256":"{report.payload_sha256}"'
    assert serialized_report.count(payload_token) == 1
    assert serialized_report.count(digest_token) == 1
    serialized_report = serialized_report.replace(
        payload_token,
        f'"payload":{serialized_payload}',
        1,
    ).replace(
        digest_token,
        f'"payload_sha256":"{mutated_digest}"',
        1,
    )
    asserted = json.loads(serialized_report)
    assert asserted["payload"] == intended_payload
    assert asserted["payload_sha256"] == mutated_digest
    assert mutated_digest == sha256(serialized_payload.encode("utf-8")).hexdigest()
    assert mutated_digest != report.payload_sha256
    with pytest.raises(ValidationError, match="verdict"):
        G2GradientOracleReport.model_validate_json(serialized_report, strict=True)


def test_gate_8a_report_rejects_direct_status_mutation() -> None:
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    document = g2_runner.build_g2_ledger_document(
        _synthetic_scientific_evidence(),
        report.payload.verdict,
        report.status,
    )
    asserted = report.model_dump()
    asserted["status"] = (
        G2RunStatus.PASSED if report.status is G2RunStatus.FAILED else G2RunStatus.FAILED
    )

    with pytest.raises(ValidationError, match="status drifted"):
        G2GradientOracleReport.model_validate(asserted, strict=True)
    status_row = next(row for row in document.rows if row.row_id == "report:status")
    assert status_row.value == report.status.value


def test_gate_8a_replay_rejects_rehashed_recorded_runtime_version_mutation(
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    payload_data = report.payload.model_dump()
    payload_data["provenance"]["numpy_version"] = "0.0.0-mutant"
    payload = G2GradientOraclePayload.model_validate(payload_data, strict=True)
    mutant = G2GradientOracleReport(
        schema_version="g2-gradient-oracle-report-v3",
        status=report.status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )

    assert mutant.payload.provenance.numpy_version == "0.0.0-mutant"
    assert mutant.payload_sha256 != report.payload_sha256
    assert (
        G2GradientOracleReport.model_validate_json(mutant.model_dump_json(), strict=True) == mutant
    )
    with pytest.raises(RuntimeError, match="replay runtime version drifted"):
        g2_runner.replay_g2_report(mutant, tmp_path)


@pytest.mark.parametrize(
    "runtime_mutation",
    ("live_thread", "bootstrap_thread", "bytecode", "pycache_prefix"),
)
def test_gate_8a_replay_requires_frozen_numerical_environment(
    runtime_mutation: Literal[
        "live_thread",
        "bootstrap_thread",
        "bytecode",
        "pycache_prefix",
    ],
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    if runtime_mutation == "live_thread":
        monkeypatch.setenv("OPENBLAS_NUM_THREADS", "2")
    elif runtime_mutation == "bootstrap_thread":
        monkeypatch.setattr(
            g2_runner,
            "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
            ("2", "1", "1", "1"),
        )
    elif runtime_mutation == "bytecode":
        monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "0")
    else:
        monkeypatch.setenv("PYTHONPYCACHEPREFIX", "/tmp/g2-wrong-pycache-prefix")

    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    with pytest.raises(RuntimeError, match="replay runtime environment is not frozen"):
        g2_runner.replay_g2_report(report, tmp_path)


def test_gate_8a_replay_rejects_numpy_preimport_state(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(g2_runner, "NUMPY_IMPORTED_BEFORE_PACKAGE", True)
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)

    with pytest.raises(RuntimeError, match="replay runtime environment is not frozen"):
        g2_runner.replay_g2_report(report, tmp_path)


@pytest.mark.parametrize("prefix_kind", ("directory", "symlink"))
def test_gate_8a_replay_rejects_existing_pycache_prefix(
    prefix_kind: Literal["directory", "symlink"],
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    prefix = tmp_path / "canonical-replay-pycache"
    if prefix_kind == "directory":
        prefix.mkdir()
    else:
        prefix.symlink_to(tmp_path / "missing-pycache-target", target_is_directory=True)
    monkeypatch.setattr(g2_runner, "PYCACHE_PREFIX", prefix)
    monkeypatch.setenv("PYTHONPYCACHEPREFIX", str(prefix))

    with pytest.raises(RuntimeError, match="replay runtime environment is not frozen"):
        g2_runner.replay_g2_report(report, tmp_path)


def test_gate_8a_fresh_process_has_canonical_replay_import_state() -> None:
    assert not g2_runner.PYCACHE_PREFIX.exists()
    assert not g2_runner.PYCACHE_PREFIX.is_symlink()
    environment = os.environ.copy()
    for name in g2_runner.NUMERICAL_THREAD_ENVIRONMENT:
        environment[name] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONPYCACHEPREFIX"] = str(g2_runner.PYCACHE_PREFIX)
    script = "\n".join(
        (
            "import json",
            "import os",
            "import sys",
            "from ns_persistence.experiments import g2_gradient_oracle as runner",
            "evidence = (",
            "    runner.NUMPY_IMPORTED_BEFORE_PACKAGE,",
            "    runner.NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,",
            "    tuple(os.environ.get(name) for name in runner.NUMERICAL_THREAD_ENVIRONMENT),",
            "    (runner.PYCACHE_PREFIX.exists(), runner.PYCACHE_PREFIX.is_symlink()),",
            ")",
            "sys.stdout.write(json.dumps(evidence))",
        )
    )
    result = subprocess.run(
        (sys.executable, "-c", script),
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == [
        False,
        ["1", "1", "1", "1"],
        ["1", "1", "1", "1"],
        [False, False],
    ]
    assert not g2_runner.PYCACHE_PREFIX.exists()
    assert not g2_runner.PYCACHE_PREFIX.is_symlink()


def test_gate_8a_replays_complete_retained_canonical_evidence(
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint, exact_terminal_replay=True)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)

    assert {path.name for path in checkpoint_directory.iterdir()} == {
        g2_runner.CONFIG_FILENAME,
        g2_runner.FIXTURE_ARCHIVE_FILENAME,
        g2_runner.LEDGER_FILENAME,
        g2_runner.REPORT_FILENAME,
        g2_runner.TERMINAL_ARCHIVE_FILENAME,
    }
    assert g2_runner.replay_g2_report(report, tmp_path)


def test_gate_8a_replay_rejects_hash_consistent_semantic_ledger_mutation(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    scientific = g2_runner._G2ScientificEvidence(
        fixtures=report.payload.fixtures,
        structures=report.payload.structures,
        exact_refinements=report.payload.exact_refinements,
        nonlinear_refinements=report.payload.nonlinear_refinements,
        nonlinear_jvp=report.payload.nonlinear_jvp,
        derivatives=report.payload.derivatives,
        identities=report.payload.identities,
    )
    document = g2_runner.build_g2_ledger_document(
        scientific,
        report.payload.verdict,
        report.status,
    )
    ledger_data = document.model_dump()
    ledger_data["rows"][0]["value"] = "true" if document.rows[0].value == "false" else "false"
    mutated_document = G2LedgerDocument.model_validate(ledger_data, strict=True)
    ledger_path = checkpoint_directory / g2_runner.LEDGER_FILENAME
    ledger_path.write_text(g2_runner.render_g2_ledger(mutated_document), encoding="utf-8")

    payload_data = report.payload.model_dump()
    ledger_artifact = next(
        artifact
        for artifact in payload_data["provenance"]["artifacts"]
        if artifact["role"] == "ledger"
    )
    ledger_artifact["sha256"] = g2_runner.sha256_file(ledger_path)
    payload = G2GradientOraclePayload.model_validate(payload_data, strict=True)
    mutated_report = G2GradientOracleReport(
        schema_version="g2-gradient-oracle-report-v3",
        status=report.status,
        payload=payload,
        payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )

    assert (
        G2GradientOracleReport.model_validate_json(
            mutated_report.model_dump_json(),
            strict=True,
        )
        == mutated_report
    )
    zero_field = np.zeros((3, 32, 32, 32), dtype="<c16")
    retained_terminals = tuple((name, zero_field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)

    def deterministic_expected_terminals(
        config: G2GradientOracleConfig,
        fixture_members: g2_runner.G2FieldMembers,
    ) -> g2_runner.G2FieldMembers:
        del config, fixture_members
        return retained_terminals

    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        deterministic_expected_terminals,
    )
    with pytest.raises(RuntimeError, match="semantic ledger"):
        g2_runner.replay_g2_report(mutated_report, tmp_path)


def test_gate_8a_replay_rejects_hash_consistent_coefficient_mutation(
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    fixture_path = checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME
    members = list(g2_runner.read_and_verify_g2_archive(report.payload.archives[0], fixture_path))
    mutated_members = []
    for name, field in members:
        mutated = field.copy()
        if name == "shear_initial_hat":
            mutated[0, 0, 1, 0] *= 1.0001
        mutated_members.append((name, mutated))
    mutant = _replace_retained_fixture_archive(
        report,
        checkpoint_directory,
        tuple(mutated_members),
    )

    assert (
        G2GradientOracleReport.model_validate_json(mutant.model_dump_json(), strict=True) == mutant
    )
    with pytest.raises(RuntimeError, match="fixture coefficient"):
        g2_runner.replay_g2_report(mutant, tmp_path)


def test_gate_8a_replay_rejects_rehashed_subnormal_shear_coefficient_mutation(
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    fixture_path = checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME
    members = g2_runner.read_and_verify_g2_archive(report.payload.archives[0], fixture_path)
    smallest_positive = np.nextafter(0.0, 1.0)
    mutated_members = []
    for name, field in members:
        mutated = field.copy()
        if name == "shear_initial_hat":
            original_bytes = mutated.tobytes(order="C")
            assert mutated[0, 0, 1, 1] == 0.0
            assert mutated[0, 0, -1, -1] == 0.0
            mutated[0, 0, 1, 1] = smallest_positive
            mutated[0, 0, -1, -1] = smallest_positive
            assert mutated.tobytes(order="C") != original_bytes
        mutated_members.append((name, mutated))
    mutant = _replace_retained_fixture_archive(
        report,
        checkpoint_directory,
        tuple(mutated_members),
    )

    assert (
        G2GradientOracleReport.model_validate_json(mutant.model_dump_json(), strict=True) == mutant
    )
    with pytest.raises(RuntimeError, match="fixture coefficient replay drifted"):
        g2_runner.replay_g2_report(mutant, tmp_path)


def test_gate_8a_replay_exactly_compares_every_terminal_archive_member(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    terminal_path = checkpoint_directory / g2_runner.TERMINAL_ARCHIVE_FILENAME
    terminal_members = g2_runner.read_and_verify_g2_archive(
        report.payload.archives[1],
        terminal_path,
    )

    def deterministic_expected_terminals(
        config: G2GradientOracleConfig,
        fixture_members: g2_runner.G2FieldMembers,
    ) -> g2_runner.G2FieldMembers:
        del config, fixture_members
        return terminal_members

    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        deterministic_expected_terminals,
    )
    smallest_positive = np.nextafter(0.0, 1.0)
    for terminal_member_name in G2_TERMINAL_MEMBER_NAMES:
        mutated_members = []
        for name, field in terminal_members:
            mutated = field.copy()
            if name == terminal_member_name:
                original_bytes = mutated.tobytes(order="C")
                mutated[0, 0, 1, 1] = smallest_positive
                assert mutated.tobytes(order="C") != original_bytes
            mutated_members.append((name, mutated))
        mutant = _replace_retained_terminal_archive(
            report,
            checkpoint_directory,
            tuple(mutated_members),
        )

        assert (
            G2GradientOracleReport.model_validate_json(
                mutant.model_dump_json(),
                strict=True,
            )
            == mutant
        )
        with pytest.raises(RuntimeError, match="terminal coefficient replay drifted"):
            g2_runner.replay_g2_report(mutant, tmp_path)


def test_gate_8a_replay_rejects_terminal_builder_fixture_mutation(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    smallest_positive = np.nextafter(0.0, 1.0)

    def mutating_terminal_builder(
        config: G2GradientOracleConfig,
        fixture_members: g2_runner.G2FieldMembers,
    ) -> g2_runner.G2FieldMembers:
        del config
        fixture_members[0][1][0, 0, 1, 1] = smallest_positive
        zero_field = np.zeros((3, 32, 32, 32), dtype="<c16")
        return tuple((name, zero_field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)

    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        mutating_terminal_builder,
    )
    with pytest.raises(RuntimeError, match="mutated deterministic fixtures"):
        g2_runner.replay_g2_report(report, tmp_path)


def test_gate_8a_replay_rejects_subsemantic_exact_target_boundary_mutation(
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    fixture_path = checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME
    terminal_path = checkpoint_directory / g2_runner.TERMINAL_ARCHIVE_FILENAME
    members = g2_runner.read_and_verify_g2_archive(report.payload.archives[0], fixture_path)
    scale = sqrt(1.0 + 5.0e-13)
    mutated_members = tuple(
        (name, field * scale if name in {"shear_initial_hat", "shear_direction_hat"} else field)
        for name, field in members
    )
    mutant = _replace_retained_fixture_archive(
        report,
        checkpoint_directory,
        mutated_members,
    )
    terminals = g2_runner.read_and_verify_g2_archive(report.payload.archives[1], terminal_path)
    reconstructed = g2_runner.build_g2_scientific_evidence(
        report.payload.config,
        mutated_members,
        terminals,
    )
    recorded_shear = report.payload.fixtures[0]
    reconstructed_shear = reconstructed.fixtures[0]
    semantic_radius = g2_models.G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE

    assert recorded_shear.passed
    assert not reconstructed_shear.passed
    assert abs(reconstructed_shear.initial_enstrophy - recorded_shear.initial_enstrophy) < (
        semantic_radius * recorded_shear.initial_enstrophy
    )
    assert mutant.status is report.status
    with pytest.raises(RuntimeError, match="fixture coefficient"):
        g2_runner.replay_g2_report(mutant, tmp_path)


@pytest.mark.parametrize("categorical_gate", ("zero_mean_exact", "outside_mask_exact"))
def test_gate_8a_replay_rejects_tiny_nonzero_categorical_coefficients(
    categorical_gate: NonblankText,
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    fixture_path = checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME
    terminal_path = checkpoint_directory / g2_runner.TERMINAL_ARCHIVE_FILENAME
    members = g2_runner.read_and_verify_g2_archive(report.payload.archives[0], fixture_path)
    mutated_members = []
    tiny = np.nextafter(0.0, 1.0)
    for name, field in members:
        mutated = field.copy()
        if name == "shear_initial_hat":
            index = (0, 0, 0, 0) if categorical_gate == "zero_mean_exact" else (0, 11, 0, 0)
            mutated[index] = tiny
        mutated_members.append((name, mutated))
    canonical_mutated_members = tuple(mutated_members)
    mutant = _replace_retained_fixture_archive(
        report,
        checkpoint_directory,
        canonical_mutated_members,
    )
    terminals = g2_runner.read_and_verify_g2_archive(report.payload.archives[1], terminal_path)
    reconstructed = g2_runner.build_g2_scientific_evidence(
        report.payload.config,
        canonical_mutated_members,
        terminals,
    )
    structure = next(
        item for item in reconstructed.structures if item.member_name == "shear_initial_hat"
    )

    if categorical_gate == "zero_mean_exact":
        assert not structure.zero_mean_exact
        assert structure.outside_mask_exact
    else:
        assert structure.zero_mean_exact
        assert not structure.outside_mask_exact
    assert not structure.passed
    with pytest.raises(RuntimeError, match="fixture coefficient"):
        g2_runner.replay_g2_report(mutant, tmp_path)


@pytest.mark.parametrize(
    ("categorical_gate", "negative_zero_components"),
    (
        ("zero_mean_exact", (-0.0, 0.0)),
        ("outside_mask_exact", (0.0, -0.0)),
    ),
)
def test_gate_8a_replay_rejects_bitwise_negative_zero_categorical_coefficients(
    categorical_gate: NonblankText,
    negative_zero_components: tuple[float, float],
    tmp_path: TemporaryDirectory,
    canonical_replay_import_state: None,
) -> None:
    del canonical_replay_import_state
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _retained_report(tmp_path, checkpoint)
    checkpoint_directory = tmp_path.joinpath(*Path(checkpoint).parts)
    fixture_path = checkpoint_directory / g2_runner.FIXTURE_ARCHIVE_FILENAME
    terminal_path = checkpoint_directory / g2_runner.TERMINAL_ARCHIVE_FILENAME
    members = g2_runner.read_and_verify_g2_archive(report.payload.archives[0], fixture_path)
    mutated_members = []
    negative_zero = np.asarray(negative_zero_components, dtype="<f8").view("<c16")[0]
    for name, field in members:
        mutated = field.copy()
        if name == "shear_initial_hat":
            index = (0, 0, 0, 0) if categorical_gate == "zero_mean_exact" else (0, 11, 0, 0)
            original_bytes = mutated[index].tobytes()
            mutated[index] = negative_zero
            assert mutated[index] == 0.0
            assert not bool(mutated[index] != 0.0)
            assert mutated[index].tobytes() != original_bytes
        mutated_members.append((name, mutated))
    canonical_mutated_members = tuple(mutated_members)
    mutant = _replace_retained_fixture_archive(
        report,
        checkpoint_directory,
        canonical_mutated_members,
    )
    terminals = g2_runner.read_and_verify_g2_archive(report.payload.archives[1], terminal_path)
    reconstructed = g2_runner.build_g2_scientific_evidence(
        report.payload.config,
        canonical_mutated_members,
        terminals,
    )
    structure = next(
        item for item in reconstructed.structures if item.member_name == "shear_initial_hat"
    )

    if categorical_gate == "zero_mean_exact":
        assert not structure.zero_mean_exact
        assert structure.outside_mask_exact
    else:
        assert structure.zero_mean_exact
        assert not structure.outside_mask_exact
    assert not structure.passed
    with pytest.raises(RuntimeError, match="fixture coefficient"):
        g2_runner.replay_g2_report(mutant, tmp_path)


def test_gate_8a_provenance_requires_exact_command_environment_and_support_roles() -> None:
    report = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    provenance = report.payload.provenance

    command_data = provenance.model_dump()
    command_data["replay_command"] = "uv run python wrong.py"
    with pytest.raises(ValidationError, match="replay command"):
        type(provenance).model_validate(command_data, strict=True)

    environment_data = provenance.model_dump()
    environment_data["environment"][0]["value"] = "2"
    with pytest.raises(ValidationError, match="environment"):
        type(provenance).model_validate(environment_data, strict=True)

    role_data = provenance.model_dump()
    role_data["artifacts"][0]["role"] = "ledger"
    with pytest.raises(ValidationError):
        type(provenance).model_validate(role_data, strict=True)

    closure_data = provenance.model_dump()
    closure_data["source_closure"] = (
        *closure_data["source_closure"],
        G2FileDigest(
            path="unexpected.py",
            sha256=_digest("unexpected"),
        ).model_dump(),
    )
    with pytest.raises(ValidationError, match="source closure"):
        type(provenance).model_validate(closure_data, strict=True)

    runtime_lock_data = provenance.model_dump()
    runtime_closure = list(runtime_lock_data["source_closure"])
    runtime_path = g2_models.G2_RUNTIME_SOURCE_LOCKS[0][0]
    for item in runtime_closure:
        if item["path"] == runtime_path:
            item["sha256"] = _digest("mutated runtime lock")
    runtime_lock_data["source_closure"] = tuple(runtime_closure)
    with pytest.raises(ValidationError, match="runtime source lock"):
        type(provenance).model_validate(runtime_lock_data, strict=True)


def test_gate_8a_source_snapshot_retains_full_deterministic_git_status(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    subprocess.run(("git", "init", "--quiet"), cwd=repository, check=True)
    subprocess.run(
        ("git", "config", "user.email", "g2-test@example.invalid"),
        cwd=repository,
        check=True,
    )
    subprocess.run(
        ("git", "config", "user.name", "Gate 8A Test"),
        cwd=repository,
        check=True,
    )
    tracked_contents = {
        "closure.txt": "closure\n",
        "modified.txt": "before\n",
        "deleted.txt": "delete me\n",
        "old name.txt": "renamed\n",
    }
    for path, content in tracked_contents.items():
        (repository / path).write_text(content, encoding="utf-8")
    subprocess.run(("git", "add", "."), cwd=repository, check=True)
    subprocess.run(
        ("git", "commit", "--quiet", "-m", "test: establish snapshot"),
        cwd=repository,
        check=True,
    )
    (repository / "old name.txt").rename(repository / "new name.txt")
    subprocess.run(
        ("git", "add", "--", "old name.txt", "new name.txt"),
        cwd=repository,
        check=True,
    )
    (repository / "modified.txt").write_text("after\n", encoding="utf-8")
    (repository / "deleted.txt").unlink()
    untracked = repository / "untracked" / "nested" / "evidence.txt"
    untracked.parent.mkdir(parents=True)
    untracked.write_text("expanded\n", encoding="utf-8")
    bytecode = repository / "package" / "__pycache__" / "module.cpython-312.pyc"
    bytecode.parent.mkdir(parents=True)
    bytecode.write_bytes(b"visible bytecode")
    quoted = repository / 'quote"name.txt'
    quoted.write_text("unquoted under -z\n", encoding="utf-8")
    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", repository)
    monkeypatch.setattr(g2_runner, "G2_SOURCE_CLOSURE_PATHS", ("closure.txt",))

    preflight = g2_runner._source_snapshot()
    staging = repository / "run-owned" / "staging" / "artifact.txt"
    staging.parent.mkdir(parents=True)
    staging.write_text("owned\n", encoding="utf-8")
    prepublication = g2_runner._source_snapshot()

    expected_status = subprocess.run(
        (
            "git",
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
        ),
        cwd=repository,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8", errors="surrogateescape")
    assert prepublication.git_status.porcelain_v1_z == expected_status
    assert (
        G2GitStatusSnapshot.model_validate(
            prepublication.git_status.model_dump(),
            strict=True,
        )
        == prepublication.git_status
    )
    status_mutation = prepublication.git_status.model_dump()
    status_mutation["porcelain_v1_z"] += "?? concealed.txt\0"
    with pytest.raises(ValidationError, match="status payload or digest"):
        G2GitStatusSnapshot.model_validate(status_mutation, strict=True)
    entries = prepublication.git_status.entries
    rename = next(entry for entry in entries if entry.index_status == "R")
    assert (rename.path, rename.source_path) == ("new name.txt", "old name.txt")
    assert any(entry.worktree_status == "M" and entry.path == "modified.txt" for entry in entries)
    assert any(entry.worktree_status == "D" and entry.path == "deleted.txt" for entry in entries)
    assert any(entry.path == "untracked/nested/evidence.txt" for entry in entries)
    assert any(entry.path == "package/__pycache__/module.cpython-312.pyc" for entry in entries)
    assert any(entry.path == 'quote"name.txt' for entry in entries)
    assert "old name.txt" in prepublication.dirty_paths
    assert "new name.txt" in prepublication.dirty_paths
    cross_boundary_rename = G2GitStatusSnapshot.from_porcelain_v1_z(
        "R  run-owned/new.txt\0outside/old.txt\0"
    )
    assert cross_boundary_rename.excluding(("run-owned",)) == cross_boundary_rename
    assert g2_runner.require_clean_g2_source_closure(preflight)
    assert g2_runner.require_unchanged_g2_source_state(
        preflight,
        prepublication,
        (g2_runner.G2_CANONICAL_CHECKPOINT, "run-owned"),
    )

    (repository / "unrelated.txt").write_text("race\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="checkout changed"):
        g2_runner.require_unchanged_g2_source_state(
            preflight,
            g2_runner._source_snapshot(),
            (g2_runner.G2_CANONICAL_CHECKPOINT, "run-owned"),
        )


def test_gate_8a_source_lock_mismatch_stops_before_numerics_and_publication(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    report = _synthetic_report(checkpoint)
    locked_path = G2_SOURCE_LOCKS[0][1]
    mutated_closure = tuple(
        G2FileDigest(path=item.path, sha256=_digest("mutated"))
        if item.path == locked_path
        else item
        for item in report.payload.provenance.source_closure
    )
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision="0" * 40,
        branch_or_detached="test",
        tags=(),
        git_status=G2GitStatusSnapshot.from_porcelain_v1_z(""),
        dirty_paths=(),
        source_closure=mutated_closure,
    )
    output_directory = tmp_path / checkpoint

    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_runtime_environment", lambda: True)
    monkeypatch.setattr(g2_runner, "_observed_process", lambda: _synthetic_process(checkpoint))
    monkeypatch.setattr(
        g2_runner,
        "require_frozen_g2_invocation",
        lambda output, process: True,
    )
    monkeypatch.setattr(g2_runner, "_source_snapshot", lambda: snapshot)
    monkeypatch.setattr(
        g2_runner,
        "build_g2_fixture_members",
        lambda config: pytest.fail("numerical fixture builder was called"),
    )
    monkeypatch.setattr(
        g2_runner,
        "publish_g2_checkpoint",
        lambda staging, output: pytest.fail("publisher was called"),
    )

    with pytest.raises(RuntimeError, match="source lock"):
        g2_runner.run_g2_gradient_oracle(output_directory)

    assert not output_directory.exists()
    assert not tuple(output_directory.parent.glob(f".{output_directory.name}-*"))
    assert _retained_attempt_marker(tmp_path).run_id == g2_models.G2_RUN_ID


def test_gate_8a_attempt_marker_is_typed_durable_and_exclusive(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    marker = g2_runner._build_attempt_marker(
        checkpoint,
        datetime(2026, 9, 2, tzinfo=UTC),
        _synthetic_process(checkpoint),
    )
    marker_path = tmp_path / "attempt.json"
    fsync_kinds: list[NonblankText] = []
    real_fsync = os.fsync

    def observed_fsync(descriptor: int) -> None:
        mode = os.fstat(descriptor).st_mode
        fsync_kinds.append("directory" if S_ISDIR(mode) else "file")
        real_fsync(descriptor)

    monkeypatch.setattr(os, "fsync", observed_fsync)
    artifact = g2_runner.create_g2_attempt_marker(marker_path, marker)

    assert (
        G2AttemptMarker.model_validate_json(
            marker_path.read_text(encoding="utf-8"),
            strict=True,
        )
        == marker
    )
    assert fsync_kinds == ["file", "directory"]
    assert artifact.role == "attempt_marker"
    assert artifact.sha256 == g2_runner.sha256_file(marker_path)
    with pytest.raises(FileExistsError):
        g2_runner.create_g2_attempt_marker(marker_path, marker)


def test_gate_8a_attempt_marker_refuses_partial_existing_bytes(
    tmp_path: TemporaryDirectory,
) -> None:
    marker_path = tmp_path / "attempt.json"
    marker_path.write_bytes(b'{"schema_version":')
    marker = g2_runner._build_attempt_marker(
        g2_runner.G2_CANONICAL_CHECKPOINT,
        datetime(2026, 9, 2, tzinfo=UTC),
        _synthetic_process(g2_runner.G2_CANONICAL_CHECKPOINT),
    )

    with pytest.raises(FileExistsError):
        g2_runner.create_g2_attempt_marker(marker_path, marker)

    assert marker_path.read_bytes() == b'{"schema_version":'


@pytest.mark.parametrize(
    "failure_phase",
    (
        "snapshot",
        "staging",
        "config",
        "fixture",
        "terminals",
        "fixture_archive",
        "terminal_archive",
        "archive_replay",
        "scientific",
        "ledger",
        "prepublication",
        "report",
        "replay",
        "staging_fsync",
        "final_snapshot",
        "final_locks",
        "publish",
    ),
)
def test_gate_8a_attempt_marker_survives_every_later_phase_failure(
    failure_phase: NonblankText,
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    scientific = _synthetic_scientific_evidence()
    template = _synthetic_report(checkpoint).payload.provenance
    marker_status = G2GitStatusSnapshot.from_porcelain_v1_z(
        f"?? {g2_models.G2_ATTEMPT_MARKER_PATH}\0"
    )
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision=template.git_revision,
        branch_or_detached=template.branch_or_detached,
        tags=template.tags,
        git_status=marker_status,
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH,),
        source_closure=template.source_closure,
    )
    field = np.zeros((3, 32, 32, 32), dtype="<c16")
    fixture_members = tuple((name, field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    terminal_members = tuple((name, field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)
    write_text_file = g2_runner._write_text_file
    write_archive = g2_runner.write_canonical_g2_archive
    read_archive = g2_runner.read_and_verify_g2_archive
    write_ledger = g2_runner._write_ledger
    fsync_directory = g2_runner._fsync_directory
    require_source_locks = g2_runner.require_frozen_g2_source_locks
    source_snapshot_count = 0
    fsync_count = 0
    source_lock_count = 0

    def injected_failure(*arguments: object, **keywords: object) -> Never:
        del arguments, keywords
        raise RuntimeError(f"injected {failure_phase} failure")

    def stable_snapshot() -> g2_runner._G2SourceSnapshot:
        nonlocal source_snapshot_count
        source_snapshot_count += 1
        if (
            (failure_phase == "snapshot" and source_snapshot_count == 1)
            or (failure_phase == "prepublication" and source_snapshot_count == 2)
            or (failure_phase == "final_snapshot" and source_snapshot_count == 3)
        ):
            injected_failure()
        return snapshot

    def stable_fixtures(config: G2GradientOracleConfig) -> g2_runner.G2FieldMembers:
        del config
        return fixture_members

    def stable_terminals(
        config: G2GradientOracleConfig,
        fixtures: g2_runner.G2FieldMembers,
    ) -> g2_runner.G2FieldMembers:
        del config, fixtures
        return terminal_members

    def stable_scientific_evidence(
        config: G2GradientOracleConfig,
        fixtures: g2_runner.G2FieldMembers,
        terminals: g2_runner.G2FieldMembers,
    ) -> g2_runner._G2ScientificEvidence:
        del config, fixtures, terminals
        return scientific

    def successful_replay(
        report: G2GradientOracleReport,
        repository_root: TemporaryDirectory,
        checkpoint_directory: TemporaryDirectory | None = None,
    ) -> GatePassedFlag:
        del report, repository_root, checkpoint_directory
        return True

    def unused_publish(
        staging: TemporaryDirectory,
        output: TemporaryDirectory,
    ) -> None:
        del staging, output

    def phase_write_text(path: TemporaryDirectory, content: NonblankText) -> None:
        is_report = path.name == g2_runner.REPORT_FILENAME
        if (failure_phase == "config" and not is_report) or (
            failure_phase == "report" and is_report
        ):
            injected_failure()
        write_text_file(path, content)

    def phase_write_archive(
        path: TemporaryDirectory,
        role: Literal["fixtures", "terminals"],
        artifact_path: ArtifactPath,
        members: g2_runner.G2FieldMembers,
    ) -> G2ArchiveEvidence:
        if (failure_phase == "fixture_archive" and role == "fixtures") or (
            failure_phase == "terminal_archive" and role == "terminals"
        ):
            injected_failure()
        return write_archive(path, role, artifact_path, members)

    def phase_read_archive(
        evidence: G2ArchiveEvidence,
        path: TemporaryDirectory,
    ) -> g2_runner.G2FieldMembers:
        if failure_phase == "archive_replay":
            injected_failure()
        return read_archive(evidence, path)

    def phase_write_ledger(
        path: TemporaryDirectory,
        document: G2LedgerDocument,
    ) -> None:
        if failure_phase == "ledger":
            injected_failure()
        write_ledger(path, document)

    def phase_fsync_directory(directory: TemporaryDirectory) -> None:
        nonlocal fsync_count
        fsync_count += 1
        if failure_phase == "staging_fsync" and fsync_count == 2:
            injected_failure()
        fsync_directory(directory)

    def phase_source_locks(source_snapshot: g2_runner._G2SourceSnapshot) -> GatePassedFlag:
        nonlocal source_lock_count
        source_lock_count += 1
        if failure_phase == "final_locks" and source_lock_count == 2:
            injected_failure()
        return require_source_locks(source_snapshot)

    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_runtime_environment", lambda: True)
    monkeypatch.setattr(g2_runner, "_observed_process", lambda: _synthetic_process(checkpoint))
    monkeypatch.setattr(g2_runner, "require_frozen_g2_invocation", lambda output, process: True)
    monkeypatch.setattr(
        g2_runner,
        "_source_snapshot",
        stable_snapshot,
    )
    if failure_phase == "staging":
        monkeypatch.setattr(g2_runner, "mkdtemp", injected_failure)
    monkeypatch.setattr(
        g2_runner,
        "build_g2_fixture_members",
        injected_failure if failure_phase == "fixture" else stable_fixtures,
    )
    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        injected_failure if failure_phase == "terminals" else stable_terminals,
    )
    monkeypatch.setattr(
        g2_runner,
        "build_g2_scientific_evidence",
        injected_failure if failure_phase == "scientific" else stable_scientific_evidence,
    )
    monkeypatch.setattr(g2_runner, "_write_text_file", phase_write_text)
    monkeypatch.setattr(g2_runner, "write_canonical_g2_archive", phase_write_archive)
    monkeypatch.setattr(g2_runner, "read_and_verify_g2_archive", phase_read_archive)
    monkeypatch.setattr(g2_runner, "_write_ledger", phase_write_ledger)
    monkeypatch.setattr(g2_runner, "_fsync_directory", phase_fsync_directory)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_source_locks", phase_source_locks)
    monkeypatch.setattr(
        g2_runner,
        "replay_g2_report",
        injected_failure if failure_phase == "replay" else successful_replay,
    )
    monkeypatch.setattr(
        g2_runner,
        "publish_g2_checkpoint",
        injected_failure if failure_phase == "publish" else unused_publish,
    )
    output_directory = tmp_path / checkpoint

    with pytest.raises(RuntimeError, match=f"injected {failure_phase} failure"):
        g2_runner.run_g2_gradient_oracle(
            output_directory,
            timestamp=datetime(2026, 9, 2, tzinfo=UTC),
        )

    assert _retained_attempt_marker(tmp_path).run_id == g2_models.G2_RUN_ID
    assert not output_directory.exists()
    assert not tuple(output_directory.parent.glob(f".{output_directory.name}-*"))
    with pytest.raises(FileExistsError):
        g2_runner.run_g2_gradient_oracle(output_directory)


@pytest.mark.parametrize(
    "dirty_path",
    (
        "sources/arXiv-1605.05742-ayala-protas-2017.tex",
        "README.md",
        "sources/README.md",
        "uv.lock",
        "private-plans/g2-gradient-oracle-gate.md",
        "private-plans/g2-gradient-oracle-gate-v2.md",
        "private-plans/g2-gradient-oracle-gate-v3.md",
        "research/g2-gate8a-v1-preproduction-no-go.md",
        "research/g2-gate8a-v2-production-invalid.md",
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-fixtures.npz",
    ),
)
def test_gate_8a_dirty_runtime_dependency_stops_before_numerics(
    dirty_path: ArtifactPath,
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    template = _synthetic_report(checkpoint).payload.provenance
    git_status = G2GitStatusSnapshot.from_porcelain_v1_z(f" M {dirty_path}\0")
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision=template.git_revision,
        branch_or_detached=template.branch_or_detached,
        tags=template.tags,
        git_status=git_status,
        dirty_paths=(dirty_path,),
        source_closure=template.source_closure,
    )
    output_directory = tmp_path / checkpoint
    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_runtime_environment", lambda: True)
    monkeypatch.setattr(g2_runner, "_observed_process", lambda: _synthetic_process(checkpoint))
    monkeypatch.setattr(g2_runner, "require_frozen_g2_invocation", lambda output, process: True)
    monkeypatch.setattr(g2_runner, "_source_snapshot", lambda: snapshot)
    monkeypatch.setattr(
        g2_runner,
        "build_g2_fixture_members",
        lambda config: pytest.fail("numerical fixture builder was called"),
    )

    with pytest.raises(RuntimeError, match="runtime dependency"):
        g2_runner.run_g2_gradient_oracle(output_directory)

    assert not output_directory.exists()
    assert not tuple(output_directory.parent.glob(f".{output_directory.name}-*"))
    assert _retained_attempt_marker(tmp_path).run_id == g2_models.G2_RUN_ID


@pytest.mark.parametrize("closure_mutation", ("missing", "reordered", "extra"))
def test_gate_8a_source_closure_shape_fails_closed(
    closure_mutation: NonblankText,
) -> None:
    template = _synthetic_report(g2_runner.G2_CANONICAL_CHECKPOINT).payload.provenance
    closure = list(template.source_closure)
    if closure_mutation == "missing":
        closure.pop()
    elif closure_mutation == "reordered":
        closure[0], closure[1] = closure[1], closure[0]
    else:
        closure.append(G2FileDigest(path="unexpected.txt", sha256=_digest("unexpected")))
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision=template.git_revision,
        branch_or_detached=template.branch_or_detached,
        tags=template.tags,
        git_status=template.preflight_git_status,
        dirty_paths=template.dirty_paths,
        source_closure=tuple(closure),
    )

    with pytest.raises(RuntimeError, match="closure membership or order"):
        g2_runner.require_clean_g2_source_closure(snapshot)


def test_gate_8a_source_snapshot_rejects_symlinked_closure_member(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "target.txt"
    target.write_text("bytes\n", encoding="utf-8")
    (tmp_path / "closure.txt").symlink_to(target)
    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)

    with pytest.raises(FileNotFoundError, match="regular file"):
        g2_runner._regular_file_digest("closure.txt")


def test_canonical_gate_8a_archive_is_deterministic_and_corruption_sensitive(
    tmp_path: TemporaryDirectory,
) -> None:
    field = np.zeros((3, 32, 32, 32), dtype="<c16")
    members = tuple((name, field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    first = tmp_path / "first.npz"
    second = tmp_path / "second.npz"
    first_evidence = g2_runner.write_canonical_g2_archive(
        first,
        "fixtures",
        f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        members,
    )
    second_evidence = g2_runner.write_canonical_g2_archive(
        second,
        "fixtures",
        f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        members,
    )

    assert first_evidence.sha256 == second_evidence.sha256
    assert g2_runner.read_and_verify_g2_archive(first_evidence, first)

    first.write_bytes(first.read_bytes() + b"x")
    with pytest.raises(RuntimeError, match="digest"):
        g2_runner.read_and_verify_g2_archive(first_evidence, first)
    trailing_evidence = _archive_with_actual_digest(first_evidence, first)
    with pytest.raises(RuntimeError, match="canonical byte"):
        g2_runner.read_and_verify_g2_archive(trailing_evidence, first)


def test_canonical_gate_8a_archive_rejects_order_dtype_and_layout(
    tmp_path: TemporaryDirectory,
) -> None:
    field = np.zeros((3, 32, 32, 32), dtype="<c16")
    canonical = tuple((name, field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)

    with pytest.raises(ValueError, match="member order"):
        g2_runner.write_canonical_g2_archive(
            tmp_path / "order.npz",
            "fixtures",
            f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
            tuple(reversed(canonical)),
        )

    wrong_dtype = list(canonical)
    wrong_dtype[0] = (wrong_dtype[0][0], wrong_dtype[0][1].astype(">c16"))
    with pytest.raises(ValueError, match="dtype"):
        g2_runner.write_canonical_g2_archive(
            tmp_path / "dtype.npz",
            "fixtures",
            f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
            tuple(wrong_dtype),
        )

    noncontiguous = list(canonical)
    noncontiguous[0] = (noncontiguous[0][0], noncontiguous[0][1][:, :, :, ::-1])
    with pytest.raises(ValueError, match="layout"):
        g2_runner.write_canonical_g2_archive(
            tmp_path / "layout.npz",
            "fixtures",
            f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
            tuple(noncontiguous),
        )


def test_canonical_gate_8a_archive_rejects_compressed_members(
    tmp_path: TemporaryDirectory,
) -> None:
    field = np.zeros((3, 32, 32, 32), dtype="<c16")
    members = tuple((name, field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    canonical_path = tmp_path / "canonical.npz"
    compressed_path = tmp_path / "compressed.npz"
    evidence = g2_runner.write_canonical_g2_archive(
        canonical_path,
        "fixtures",
        f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        members,
    )
    with ZipFile(canonical_path, mode="r") as source_archive:
        with ZipFile(compressed_path, mode="x", compression=ZIP_DEFLATED) as compressed_archive:
            for member in source_archive.infolist():
                content = source_archive.read(member.filename)
                member.compress_type = ZIP_DEFLATED
                compressed_archive.writestr(member, content)
    compressed_evidence = _archive_with_actual_digest(evidence, compressed_path)

    with pytest.raises(RuntimeError, match="ZIP metadata"):
        g2_runner.read_and_verify_g2_archive(compressed_evidence, compressed_path)


def test_canonical_gate_8a_archive_rejects_archive_comments(
    tmp_path: TemporaryDirectory,
) -> None:
    field = np.zeros((3, 32, 32, 32), dtype="<c16")
    members = tuple((name, field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    archive_path = tmp_path / "commented.npz"
    evidence = g2_runner.write_canonical_g2_archive(
        archive_path,
        "fixtures",
        f"research/runs/test/{g2_runner.FIXTURE_ARCHIVE_FILENAME}",
        members,
    )
    with ZipFile(archive_path, mode="a") as archive:
        archive.comment = b"not canonical"
    commented_evidence = _archive_with_actual_digest(evidence, archive_path)

    with pytest.raises(RuntimeError, match="ZIP metadata"):
        g2_runner.read_and_verify_g2_archive(commented_evidence, archive_path)


def test_gate_8a_publisher_refuses_an_existing_empty_destination(
    tmp_path: TemporaryDirectory,
) -> None:
    staging = tmp_path / "staging"
    output = tmp_path / "output"
    staging.mkdir()
    output.mkdir()
    (staging / "evidence").write_text("sealed", encoding="utf-8")

    with pytest.raises(FileExistsError, match="already exists"):
        g2_runner.publish_g2_checkpoint(staging, output)

    assert staging.is_dir()
    assert not tuple(output.iterdir())


def test_gate_8a_publisher_atomically_rejects_destination_creation_race(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    staging = tmp_path / "staging"
    output = tmp_path / "output"
    staging.mkdir()
    (staging / "evidence").write_text("sealed", encoding="utf-8")
    atomic_rename = g2_runner._rename_directory_no_replace

    def create_destination_then_rename(
        source: TemporaryDirectory,
        destination: TemporaryDirectory,
    ) -> None:
        destination.mkdir()
        atomic_rename(source, destination)

    monkeypatch.setattr(
        g2_runner,
        "_rename_directory_no_replace",
        create_destination_then_rename,
    )

    with pytest.raises(FileExistsError, match="already exists"):
        g2_runner.publish_g2_checkpoint(staging, output)

    assert staging.is_dir()
    assert not tuple(output.iterdir())


def test_gate_8a_cli_exit_codes_separate_scientific_and_infrastructure_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = _synthetic_failed_report(g2_runner.G2_CANONICAL_CHECKPOINT)
    assert report.status is G2RunStatus.FAILED
    failed_report = report

    assert g2_runner.report_exit_code(G2RunStatus.PASSED) == 0
    assert g2_runner.report_exit_code(G2RunStatus.FAILED) == 1
    assert g2_runner.report_exit_code(G2RunStatus.INFRASTRUCTURE_FAILURE) == 2

    monkeypatch.setattr(g2_runner, "run_g2_gradient_oracle", lambda output: failed_report)
    assert g2_runner.main(("--output-directory", "research/runs/test")) == 1

    def infrastructure_failure(output: TemporaryDirectory) -> G2GradientOracleReport:
        del output
        raise OSError("infrastructure failure")

    monkeypatch.setattr(g2_runner, "run_g2_gradient_oracle", infrastructure_failure)
    assert g2_runner.main(("--output-directory", "research/runs/test")) == 2


def test_gate_8a_final_status_guard_aborts_after_replay_and_fsync_before_publish(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    scientific = _synthetic_scientific_evidence()
    template = _synthetic_report(checkpoint).payload.provenance
    fixture_field = np.zeros((3, 32, 32, 32), dtype="<c16")
    fixture_members = tuple((name, fixture_field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    terminal_members = tuple((name, fixture_field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)
    marker_status = f"?? {g2_models.G2_ATTEMPT_MARKER_PATH}\0"
    baseline = g2_runner._G2SourceSnapshot(
        git_revision=template.git_revision,
        branch_or_detached=template.branch_or_detached,
        tags=template.tags,
        git_status=G2GitStatusSnapshot.from_porcelain_v1_z(marker_status),
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH,),
        source_closure=template.source_closure,
    )
    race_status = G2GitStatusSnapshot.from_porcelain_v1_z(f"{marker_status}?? unrelated-race.txt\0")
    raced = g2_runner._G2SourceSnapshot(
        git_revision=baseline.git_revision,
        branch_or_detached=baseline.branch_or_detached,
        tags=baseline.tags,
        git_status=race_status,
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH, "unrelated-race.txt"),
        source_closure=baseline.source_closure,
    )
    snapshots = iter((baseline, baseline, raced))
    replayed = False
    fsynced = False

    def replay(
        report: G2GradientOracleReport,
        repository_root: TemporaryDirectory,
        checkpoint_directory: TemporaryDirectory | None = None,
    ) -> GatePassedFlag:
        nonlocal replayed
        del report, repository_root, checkpoint_directory
        replayed = True
        return True

    def fsync_directory(directory: TemporaryDirectory) -> None:
        nonlocal fsynced
        del directory
        fsynced = True

    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_runtime_environment", lambda: True)
    monkeypatch.setattr(g2_runner, "_observed_process", lambda: _synthetic_process(checkpoint))
    monkeypatch.setattr(g2_runner, "require_frozen_g2_invocation", lambda output, process: True)
    monkeypatch.setattr(g2_runner, "_source_snapshot", lambda: next(snapshots))
    monkeypatch.setattr(g2_runner, "build_g2_fixture_members", lambda config: fixture_members)
    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        lambda config, fixtures: terminal_members,
    )
    monkeypatch.setattr(
        g2_runner,
        "build_g2_scientific_evidence",
        lambda config, fixtures, terminals: scientific,
    )
    monkeypatch.setattr(g2_runner, "replay_g2_report", replay)
    monkeypatch.setattr(g2_runner, "_fsync_directory", fsync_directory)
    monkeypatch.setattr(
        g2_runner,
        "publish_g2_checkpoint",
        lambda staging, output: pytest.fail("publisher was called after a status race"),
    )
    output_directory = tmp_path / checkpoint

    with pytest.raises(RuntimeError, match="checkout changed"):
        g2_runner.run_g2_gradient_oracle(
            output_directory,
            timestamp=datetime(2026, 9, 2, tzinfo=UTC),
        )

    assert replayed
    assert fsynced
    assert not output_directory.exists()
    assert not tuple(output_directory.parent.glob(f".{output_directory.name}-*"))


def test_gate_8a_orchestration_replays_before_sealing_scientific_status(
    tmp_path: TemporaryDirectory,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkpoint = g2_runner.G2_CANONICAL_CHECKPOINT
    scientific = _synthetic_scientific_evidence()
    report_template = _synthetic_report(checkpoint)
    fixture_field = np.zeros((3, 32, 32, 32), dtype="<c16")
    fixture_members = tuple((name, fixture_field.copy()) for name in G2_FIXTURE_MEMBER_NAMES)
    terminal_members = tuple((name, fixture_field.copy()) for name in G2_TERMINAL_MEMBER_NAMES)
    marker_status = G2GitStatusSnapshot.from_porcelain_v1_z(
        f"?? {g2_models.G2_ATTEMPT_MARKER_PATH}\0"
    )
    snapshot = g2_runner._G2SourceSnapshot(
        git_revision="0" * 40,
        branch_or_detached="test",
        tags=(),
        git_status=marker_status,
        dirty_paths=(g2_models.G2_ATTEMPT_MARKER_PATH,),
        source_closure=report_template.payload.provenance.source_closure,
    )
    replayed = False
    events: list[NonblankText] = []
    source_snapshot_count = 0
    publish_checkpoint = g2_runner.publish_g2_checkpoint

    def replay(
        report: G2GradientOracleReport,
        repository_root: TemporaryDirectory,
        checkpoint_directory: TemporaryDirectory | None = None,
    ) -> GatePassedFlag:
        nonlocal replayed
        assert report.payload.verdict.passed
        assert repository_root == tmp_path
        assert checkpoint_directory is not None
        replayed = True
        events.append("replay")
        return True

    def source_snapshot() -> g2_runner._G2SourceSnapshot:
        nonlocal source_snapshot_count
        source_snapshot_count += 1
        events.append(f"snapshot-{source_snapshot_count}")
        return snapshot

    def fsync_directory(directory: TemporaryDirectory) -> None:
        del directory
        events.append("fsync")

    def publish(staging: TemporaryDirectory, output: TemporaryDirectory) -> None:
        events.append("publish")
        publish_checkpoint(staging, output)

    monkeypatch.setattr(g2_runner, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(g2_runner, "require_frozen_g2_runtime_environment", lambda: True)
    monkeypatch.setattr(
        g2_runner,
        "_observed_process",
        lambda: _synthetic_process(checkpoint),
    )
    monkeypatch.setattr(
        g2_runner,
        "require_frozen_g2_invocation",
        lambda output, process: True,
    )
    monkeypatch.setattr(g2_runner, "_source_snapshot", source_snapshot)
    monkeypatch.setattr(g2_runner, "build_g2_fixture_members", lambda config: fixture_members)
    monkeypatch.setattr(
        g2_runner,
        "build_g2_terminal_members",
        lambda config, fixtures: terminal_members,
    )
    monkeypatch.setattr(
        g2_runner,
        "build_g2_scientific_evidence",
        lambda config, fixtures, terminals: scientific,
    )
    monkeypatch.setattr(g2_runner, "replay_g2_report", replay)
    monkeypatch.setattr(g2_runner, "_fsync_directory", fsync_directory)
    monkeypatch.setattr(g2_runner, "publish_g2_checkpoint", publish)
    output_directory = tmp_path / checkpoint

    report = g2_runner.run_g2_gradient_oracle(
        output_directory,
        timestamp=datetime(2026, 9, 2, tzinfo=UTC),
    )

    assert replayed
    fsync_indices = tuple(index for index, event in enumerate(events) if event == "fsync")
    assert fsync_indices[0] < events.index("snapshot-1")
    assert events.index("replay") < fsync_indices[1]
    assert fsync_indices[1] < events.index("snapshot-3")
    assert events.index("snapshot-3") + 1 == events.index("publish")
    assert report.status is G2RunStatus.PASSED
    assert output_directory.is_dir()
    assert {path.name for path in output_directory.iterdir()} == {
        g2_runner.CONFIG_FILENAME,
        g2_runner.FIXTURE_ARCHIVE_FILENAME,
        g2_runner.TERMINAL_ARCHIVE_FILENAME,
        g2_runner.REPORT_FILENAME,
        g2_runner.LEDGER_FILENAME,
    }
    with pytest.raises(FileExistsError, match="already exists"):
        g2_runner.run_g2_gradient_oracle(output_directory)
    with pytest.raises(FileExistsError, match="already exists"):
        g2_runner.run_g2_gradient_oracle(output_directory)
