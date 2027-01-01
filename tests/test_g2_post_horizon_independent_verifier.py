from __future__ import annotations

import ast
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import g2_post_horizon_independent_verifier as verifier


def _aggregate_audit() -> verifier.IndependentAggregateAudit:
    return verifier.IndependentAggregateAudit(
        event_evaluation_count=6,
        qualified_event_count=6,
        observable_count=47,
        decomposition_count=24,
        chi_summary_count=6,
        shared_state_count=482,
        archived_aggregate_sha256="3" * 64,
        recomputed_aggregate_sha256="4" * 64,
        reconstructed_status="candidate_scientific_passed",
        comparisons_passed=True,
    )


def _source_authorization() -> verifier.PrimarySourceAuthorization:
    hashes = {
        "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py": "2" * 64,
        "tests/test_g2_post_horizon_independent_verifier.py": "5" * 64,
        "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py": "8" * 64,
        "tests/test_g2_post_horizon_e2_seal.py": "9" * 64,
    }
    return verifier.PrimarySourceAuthorization(
        head_commit="a" * 40,
        git_status_porcelain="",
        files=tuple(
            verifier.PrimaryAuthorizedSourceFile(
                path=path,
                sha256=hashes.get(path, "7" * 64),
            )
            for path in verifier.AUTHORIZED_SOURCE_PATHS
        ),
    )


def _resource_preflight() -> verifier.IndependentResourcePreflight:
    return verifier.IndependentResourcePreflight(
        available_disk_bytes=verifier.DISK_PREFLIGHT_MINIMUM_BYTES,
        available_memory_bytes=verifier.MEMORY_PREFLIGHT_MINIMUM_BYTES,
        prespawn_process_rss_bytes=1024,
        requested_workers=1,
        effective_workers=1,
        process_id=123,
        measured_monotonic=1.0,
        passed=True,
    )


def _attempt_marker() -> verifier.IndependentAttemptMarker:
    return verifier.IndependentAttemptMarker(
        kind="independent_attempt",
        schema_version="g2-post-horizon-independent-attempt-v1",
        plan_sha256=verifier.PLAN_SHA256,
        design_sha256=verifier.DESIGN_SHA256,
        amendment_sha256=verifier.AMENDMENT_SHA256,
        frozen_config_sha256=verifier.FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=(verifier.SOURCE_RECONNAISSANCE_RESULT_SHA256),
        source_fixed_field_result_sha256=verifier.SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=(verifier.SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256),
        initial_integrated_state_sha256=verifier.INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=verifier.FIFTH_INTEGRATED_STATE_SHA256,
        input_checkpoint_tree_sha256="1" * 64,
        input_campaign_report_sha256="3" * 64,
        input_attempt_marker_sha256="4" * 64,
        authorized_head_commit="a" * 40,
        source_authorization_before=_source_authorization(),
        verifier_source_sha256="2" * 64,
        verifier_tests_sha256="5" * 64,
        seal_source_sha256="8" * 64,
        seal_tests_sha256="9" * 64,
        numerical_thread_environment=tuple(
            (name, "1") for name in verifier.NUMERICAL_THREAD_ENVIRONMENT
        ),
        command=("verifier", "/input", "/output"),
        resource_preflight=_resource_preflight(),
        started_monotonic=1.0,
    )


def _verification_payload(
    independent_attempt_marker_sha256: verifier.Digest,
) -> verifier.IndependentVerificationPayload:
    audit = verifier.ReferenceReintegrationAudit(
        role="initial_optimizer_field",
        native_sample_count=1921,
        common_state_count=241,
        maximum_scalar_relative_error=1.0e-12,
        maximum_state_relative_error=2.0e-12,
        maximum_cfl_relative_error=3.0e-12,
        passed=True,
    )
    source_digest = verifier._source_authorization_digest(_source_authorization())
    return verifier.IndependentVerificationPayload(
        schema_version="g2-post-horizon-independent-verification-v1",
        plan_sha256=verifier.PLAN_SHA256,
        design_sha256=verifier.DESIGN_SHA256,
        amendment_sha256=verifier.AMENDMENT_SHA256,
        frozen_config_sha256=verifier.FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=(verifier.SOURCE_RECONNAISSANCE_RESULT_SHA256),
        source_fixed_field_result_sha256=verifier.SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=(verifier.SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256),
        initial_integrated_state_sha256=verifier.INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=verifier.FIFTH_INTEGRATED_STATE_SHA256,
        authorized_head_commit="a" * 40,
        source_authorization_before_sha256=source_digest,
        source_authorization_after_sha256=source_digest,
        input_checkpoint_tree_sha256="1" * 64,
        input_campaign_report_sha256="3" * 64,
        input_attempt_marker_sha256="4" * 64,
        independent_attempt_marker_sha256=independent_attempt_marker_sha256,
        verifier_source_sha256="2" * 64,
        verifier_tests_sha256="5" * 64,
        seal_source_sha256="8" * 64,
        seal_tests_sha256="9" * 64,
        audited_run_ids=verifier.expected_run_ids(),
        reference_run_ids=verifier.expected_reference_run_ids(),
        audited_common_state_count=12 * verifier.COMMON_STATE_COUNT,
        all_simpson_prefixes_recomputed=True,
        aggregate_recomputed=True,
        reference_reintegrations=(
            audit,
            audit.model_copy(update={"role": FIELD_ROLE_FIFTH}),
        ),
        aggregate_audit=_aggregate_audit(),
        reconstructed_status="candidate_scientific_passed",
        implementation_independent=True,
        scientific_ceiling=("resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"),
        clay_door="none",
        verification_passed=True,
    )


def test_verifier_source_has_no_forbidden_primary_dependencies() -> None:
    source_path = Path(verifier.__file__)
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}

    forbidden = {
        "ns_persistence.spectral",
        "ns_persistence.time_integration",
        "ns_persistence.diagnostics",
        "ns_persistence.experiments.g2_post_horizon_peak_refinement",
    }
    assert not any(
        imported_name == forbidden_name or imported_name.startswith(f"{forbidden_name}.")
        for imported_name in imported
        for forbidden_name in forbidden
    )


def test_primitive_audit_rejects_consistent_flags_with_forged_chi() -> None:
    row = verifier.synthetic_ledger_row()
    payload = row.model_dump()
    payload["chi_magnitude"] = 0.25
    payload["chi_cancellation"] = 0.5
    payload["chi_stretch"] = 0.125

    forged = verifier.PrimaryLedgerRow.model_validate(payload)

    with pytest.raises(verifier.IndependentVerificationError, match="chi_magnitude"):
        verifier.audit_ledger_primitive(forged)


def test_expected_run_set_requires_all_twelve_in_canonical_order() -> None:
    expected = verifier.expected_run_ids()

    assert len(expected) == 12
    verifier.require_all_twelve(expected)
    with pytest.raises(verifier.IndependentVerificationError, match="twelve-run coverage"):
        verifier.require_all_twelve(expected[:-1])
    with pytest.raises(verifier.IndependentVerificationError, match="twelve-run coverage"):
        verifier.require_all_twelve(tuple(reversed(expected)))


def test_reference_reintegration_requires_both_roles_exactly_once() -> None:
    calls: list[verifier.FieldRole] = []

    def record(role: verifier.FieldRole) -> verifier.ReferenceReintegrationAudit:
        calls.append(role)
        return verifier.ReferenceReintegrationAudit(
            role=role,
            native_sample_count=1921,
            common_state_count=241,
            maximum_scalar_relative_error=0.0,
            maximum_state_relative_error=0.0,
            maximum_cfl_relative_error=0.0,
            passed=True,
        )

    audits = verifier.reintegrate_both_reference_roles(record)

    assert tuple(item.role for item in audits) == verifier.FIELD_ROLES
    assert tuple(calls) == verifier.FIELD_ROLES


def test_reference_reintegration_rejects_a_mismatch() -> None:
    def mismatch(role: verifier.FieldRole) -> verifier.ReferenceReintegrationAudit:
        error = 2.0e-9 if role == "accepted_iteration_5_field" else 0.0
        return verifier.ReferenceReintegrationAudit(
            role=role,
            native_sample_count=1921,
            common_state_count=241,
            maximum_scalar_relative_error=error,
            maximum_state_relative_error=0.0,
            maximum_cfl_relative_error=0.0,
            passed=error <= verifier.SCALAR_RELATIVE_TOLERANCE,
        )

    with pytest.raises(verifier.IndependentVerificationError, match="reference reintegration"):
        verifier.reintegrate_both_reference_roles(mismatch)


def test_digest_is_deterministic_and_rejects_forgery() -> None:
    payload = _verification_payload("6" * 64)

    first = verifier.sign_verification_payload(payload)
    second = verifier.sign_verification_payload(payload)

    assert first == second
    forged = first.model_dump()
    forged["verification_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="digest"):
        verifier.IndependentVerificationArtifact.model_validate(forged)


def test_local_ifrk4_preserves_a_zero_field() -> None:
    operators = verifier.IndependentFourierOperators(12, 0.01, 0.00025)
    state = np.zeros((3, 12, 12, 12), dtype=np.complex128)

    terminal, stages = operators.ifrk4_step(state)

    assert len(stages) == 4
    assert np.count_nonzero(terminal) == 0


def test_strict_mask_excludes_boundary_and_advective_shear_is_zero() -> None:
    operators = verifier.IndependentFourierOperators(12, 0.01, 0.00025)
    state = np.zeros((3, 12, 12, 12), dtype=np.complex128)
    state[1, 3, 0, 0] = 0.5j
    state[1, 9, 0, 0] = -0.5j
    state[1, 4, 0, 0] = 7.0

    projected = operators.project(state)

    assert projected[1, 3, 0, 0] == 0.5j
    assert projected[1, 4, 0, 0] == 0.0
    assert np.max(np.abs(operators.nonlinear(projected))) == pytest.approx(0.0, abs=1.0e-15)


def test_simpson_and_temporal_order_are_recomputed() -> None:
    assert verifier.composite_simpson_prefixes((0.0, 1.0, 8.0), 1.0) == (4.0,)
    assert verifier.temporal_order_or_floor((1.0625, 1.0, 0.99609375), 1.0e-15)
    assert not verifier.temporal_order_or_floor((1.0, 1.1, 1.09), 1.0e-15)


def test_hermite_event_uses_first_persistent_bracket_and_stable_root() -> None:
    time_step = 0.005
    points = tuple(
        verifier.IndependentPeakPoint(
            step_index=index,
            physical_time=index * time_step,
            enstrophy=1.0 - (index * time_step - 0.0175) ** 2,
            stretching=-2.0 * (index * time_step - 0.0175),
            palinstrophy=0.0,
        )
        for index in range(6)
    )

    event = verifier.solve_hermite_event(points, time_step)

    assert (event.left_index, event.right_index) == (3, 4)
    assert event.root == pytest.approx(0.5)
    assert event.peak_time == pytest.approx(0.0175)
    assert event.peak_enstrophy == pytest.approx(1.0)
    assert event.second_derivative < 0.0


def _publish_fixture(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str = "independent-verification",
) -> verifier.IndependentPublishedArchive:
    attempt = _attempt_marker()
    serialized_attempt = attempt.model_dump_json().encode("utf-8") + b"\n"
    attempt_sha256 = sha256(serialized_attempt).hexdigest()
    report = verifier.sign_verification_payload(_verification_payload(attempt_sha256))
    monkeypatch.setattr(
        verifier,
        "build_independent_attempt_marker",
        lambda *_arguments: attempt,
    )
    monkeypatch.setattr(
        verifier,
        "verify_checkpoint",
        lambda *_arguments: report,
    )
    monkeypatch.setattr(
        verifier,
        "recapture_source_authorization",
        lambda expected, *_roots: expected,
    )
    return verifier.publish_independent_verification(
        tmp_path / "input",
        tmp_path / name,
        attempt.command,
        1.0,
        _resource_preflight(),
    )


def test_indexed_publication_is_atomic_complete_and_no_replace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    archive = _publish_fixture(tmp_path, monkeypatch)

    assert {item.name for item in archive.directory.iterdir()} == {
        "attempt.json",
        "independent-report.json",
        "artifact-index.json",
    }
    assert verifier.load_independent_publication(archive.directory) == archive
    with pytest.raises(verifier.IndependentVerificationError, match="not publishable"):
        verifier.publish_independent_verification(
            tmp_path / "input",
            archive.directory,
            archive.attempt.command,
            1.0,
            _resource_preflight(),
        )


def test_publication_rejects_missing_index(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    archive = _publish_fixture(tmp_path, monkeypatch)
    (archive.directory / "artifact-index.json").unlink()

    with pytest.raises(verifier.IndependentVerificationError, match="entry set"):
        verifier.load_independent_publication(archive.directory)


def test_attempt_and_index_cotamper_cannot_bypass_report_binding(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    archive = _publish_fixture(tmp_path, monkeypatch)
    changed_attempt = archive.attempt.model_copy(
        update={"command": ("verifier", "/changed-input", "/output")}
    )
    attempt_path = archive.directory / "attempt.json"
    attempt_path.write_bytes(changed_attempt.model_dump_json().encode("utf-8") + b"\n")
    changed_index = verifier.build_independent_artifact_index(archive.directory)
    (archive.directory / "artifact-index.json").write_bytes(
        changed_index.model_dump_json().encode("utf-8") + b"\n"
    )

    with pytest.raises(verifier.IndependentVerificationError, match="binding"):
        verifier.load_independent_publication(archive.directory)


def test_atomic_directory_publish_rejects_destination_creation_race(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    attempt = _attempt_marker()
    attempt_sha256 = sha256(attempt.model_dump_json().encode("utf-8") + b"\n").hexdigest()
    report = verifier.sign_verification_payload(_verification_payload(attempt_sha256))
    monkeypatch.setattr(verifier, "build_independent_attempt_marker", lambda *_args: attempt)
    monkeypatch.setattr(verifier, "verify_checkpoint", lambda *_args: report)
    monkeypatch.setattr(
        verifier,
        "recapture_source_authorization",
        lambda expected, *_roots: expected,
    )
    destination = tmp_path / "raced-output"
    rename_noreplace = verifier._rename_noreplace

    def create_competitor(source: Path, raced_destination: Path) -> None:
        raced_destination.mkdir()
        (raced_destination / "competitor").write_text("wins", encoding="utf-8")
        rename_noreplace(source, raced_destination)

    monkeypatch.setattr(verifier, "_rename_noreplace", create_competitor)

    with pytest.raises(FileExistsError):
        verifier.publish_independent_verification(
            tmp_path / "input",
            destination,
            attempt.command,
            1.0,
            _resource_preflight(),
        )

    assert (destination / "competitor").read_text(encoding="utf-8") == "wins"
    assert (tmp_path / "raced-output.partial").is_dir()


def test_source_change_after_attempt_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    expected = _source_authorization()
    expected_rows: dict[str, str] = {item.path: item.sha256 for item in expected.files}
    repository_root = Path(verifier.__file__).resolve().parents[3]

    def git_run(
        arguments: tuple[str, ...],
        **options: object,
    ) -> subprocess.CompletedProcess[str] | subprocess.CompletedProcess[bytes]:
        if "rev-parse" in arguments:
            return subprocess.CompletedProcess(
                args=arguments,
                returncode=0,
                stdout=f"{expected.head_commit}\n",
                stderr="",
            )
        return subprocess.CompletedProcess(
            args=arguments,
            returncode=0,
            stdout=b"",
            stderr=b"",
        )

    monkeypatch.setattr(
        "ns_persistence.experiments.g2_post_horizon_independent_verifier.subprocess.run",
        git_run,
    )

    def changed_hash(path: Path) -> verifier.Digest:
        relative = str(path.relative_to(repository_root))
        if relative == "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py":
            return "0" * 64
        return expected_rows[relative]

    monkeypatch.setattr(verifier, "_sha256_file", changed_hash)

    with pytest.raises(verifier.IndependentVerificationError, match="snapshot changed"):
        verifier.recapture_source_authorization(expected)


def test_infrastructure_failure_is_published_outside_scientific_directory(
    tmp_path: Path,
) -> None:
    destination = tmp_path / "scientific-output"
    artifact = verifier.publish_independent_infrastructure_invalid(
        tmp_path / "input",
        destination,
        ("verifier", "/input", str(destination)),
        verifier.IndependentVerificationError("resource preflight failed"),
        1.0,
        _resource_preflight().model_copy(update={"effective_workers": 0, "passed": False}),
        _source_authorization(),
        "1" * 64,
    )
    failure_directory = tmp_path / "scientific-output.infrastructure-invalid"

    assert not destination.exists()
    assert artifact.payload.status == "infrastructure_invalid"
    assert artifact.payload.phase == "preflight"
    assert (
        verifier.IndependentInfrastructureInvalidArtifact.model_validate_json(
            (failure_directory / "infrastructure-invalid.json").read_bytes(), strict=True
        )
        == artifact
    )
    with pytest.raises(verifier.IndependentVerificationError, match="not publishable"):
        verifier.publish_independent_infrastructure_invalid(
            tmp_path / "input",
            destination,
            artifact.payload.command,
            verifier.IndependentVerificationError("second failure"),
            1.0,
            None,
            None,
            None,
        )


FIELD_ROLE_FIFTH: verifier.FieldRole = "accepted_iteration_5_field"
