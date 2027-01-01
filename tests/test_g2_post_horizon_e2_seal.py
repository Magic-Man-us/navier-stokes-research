from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.experiments import g2_post_horizon_e2_seal as seal
from ns_persistence.experiments import (
    g2_post_horizon_independent_verifier as independent,
)
from ns_persistence.experiments import g2_post_horizon_peak_refinement as primary


def _source_files() -> tuple[seal.G2SealSourceFile, ...]:
    return tuple(
        seal.G2SealSourceFile(
            role=role,
            path=path,
            byte_count=1,
            sha256="a" * 64,
        )
        for role, path in seal.SOURCE_ROLE_PATHS
    )


def _source_authorization() -> primary.G2SourceAuthorization:
    return primary.G2SourceAuthorization(
        head_commit="5" * 40,
        git_status_porcelain="",
        files=tuple(
            primary.G2AuthorizedSourceFile(path=path, sha256="a" * 64)
            for _role, path in seal.SOURCE_ROLE_PATHS
        ),
    )


def _authority_registry() -> seal.G2SealAuthorityRegistry:
    return seal.G2SealAuthorityRegistry(
        inputs=tuple(
            seal.G2SealAuthoritativeInput(role=role, sha256=digest)
            for role, digest in seal.AUTHORITY_IDENTITIES
        )
    )


def _provenance_rows() -> tuple[seal.G2RunProvenanceRow, ...]:
    configurations = {
        configuration.configuration_id: configuration
        for configuration in primary.frozen_g2_post_horizon_protocol().configurations
    }
    rows: list[seal.G2RunProvenanceRow] = []
    for run_id in seal.expected_run_ids():
        configuration = next(
            item for identifier, item in configurations.items() if f"-{identifier}-" in run_id
        )
        rows.append(
            seal.G2RunProvenanceRow(
                run_id=run_id,
                rung="G2",
                initial_enstrophy=4.0,
                terminal_time=0.12,
                viscosity=0.01,
                grid_size=configuration.grid_size,
                time_step=configuration.time_step,
                dealias="strict_abs_k_lt_N_over_3",
                optimizer="none_fixed_field_replay",
                iterations=0,
                wall_seconds=1.0,
                terminal_enstrophy=16.0,
                terminal_enstrophy_ratio=2.0,
                status="completed",
            )
        )
    return tuple(rows)


def _valid_payload() -> seal.G2PostHorizonE2SealPayload:
    head = "5" * 40
    source_files = _source_files()
    source_snapshot = seal._source_authorization_digest(
        primary.G2SourceAuthorization(
            head_commit=head,
            git_status_porcelain="",
            files=tuple(
                primary.G2AuthorizedSourceFile(path=item.path, sha256=item.sha256)
                for item in source_files
            ),
        )
    )
    authority_registry = _authority_registry()
    authority_digest = seal._model_digest(authority_registry)
    checkpoint_tree = "2" * 64
    numerical_identity = "3" * 64
    aggregate = "4" * 64
    provenance_rows = _provenance_rows()
    provenance_digest = seal._model_digest(seal.G2ProvenanceRegistry(rows=provenance_rows))
    return seal.G2PostHorizonE2SealPayload(
        schema_version="g2-post-horizon-e2-seal-v1",
        run_id="g2-post-horizon-e2-seal",
        final_status="scientific_passed",
        plan_sha256=primary.PLAN_SHA256,
        design_sha256=primary.DESIGN_SHA256,
        amendment_sha256=primary.AMENDMENT_SHA256,
        frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
        head_commit=head,
        source_snapshot_before_sha256=source_snapshot,
        source_snapshot_after_sha256=source_snapshot,
        source_files=source_files,
        dirty_paths=(),
        authoritative_inputs=authority_registry.inputs,
        original=seal.G2OriginalEvidence(
            checkpoint_tree_sha256=checkpoint_tree,
            attempt_marker_sha256="6" * 64,
            campaign_report_sha256="7" * 64,
            artifact_index_sha256="8" * 64,
            source_closure_sha256=source_snapshot,
            head_commit=head,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_run_ids=seal.expected_run_ids(),
            candidate_status="candidate_scientific_passed",
            numerical_identity_sha256=numerical_identity,
            aggregate_sha256=aggregate,
        ),
        public_replay=seal.G2PublicReplayEvidence(
            input_checkpoint_tree_sha256=checkpoint_tree,
            attempt_marker_sha256="9" * 64,
            replay_report_sha256="b" * 64,
            artifact_index_sha256="c" * 64,
            checkpoint_tree_sha256="d" * 64,
            source_closure_sha256=source_snapshot,
            head_commit=head,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_run_ids=seal.expected_run_ids(),
            coverage_count=12,
            candidate_status="candidate_scientific_passed",
            numerical_identity_sha256=numerical_identity,
            aggregate_sha256=aggregate,
            passed=True,
        ),
        independent=seal.G2IndependentEvidence(
            input_checkpoint_tree_sha256=checkpoint_tree,
            attempt_marker_sha256="e" * 64,
            verifier_source_sha256="f" * 64,
            verifier_tests_sha256="0" * 64,
            seal_source_sha256="a" * 64,
            seal_tests_sha256="b" * 64,
            report_sha256="c" * 64,
            artifact_index_sha256="d" * 64,
            artifact_tree_sha256="e" * 64,
            source_closure_sha256=source_snapshot,
            head_commit=head,
            frozen_config_sha256=primary.FROZEN_CONFIG_SHA256,
            authoritative_inputs_sha256=authority_digest,
            canonical_reference_run_ids=independent.expected_reference_run_ids(),
            archived_aggregate_sha256=aggregate,
            recomputed_aggregate_sha256="f" * 64,
            reconstructed_status="candidate_scientific_passed",
            reference_reintegration_passed=True,
            aggregate_recomputation_passed=True,
            implementation_independent=True,
        ),
        observable_registry=seal._expected_observable_registry(True),
        provenance_rows=provenance_rows,
        provenance_rows_sha256=provenance_digest,
        evidence_tier="E2",
        scientific_ceiling=seal.SCIENTIFIC_CEILING,
        clay_door="none",
        classification="calibration_reconnaissance",
        eta_tau_sigma="undefined",
    )


def test_pass_only_seal_is_deterministic_and_has_honest_scope() -> None:
    payload = _valid_payload()
    first = seal.sign_e2_seal(payload)
    second = seal.sign_e2_seal(payload)

    assert first == second
    assert first.payload.final_status == "scientific_passed"
    assert first.payload.evidence_tier == "E2"
    assert first.payload.clay_door == "none"
    assert first.payload.eta_tau_sigma == "undefined"
    assert len(first.payload.original.canonical_run_ids) == 12
    assert len(first.payload.independent.canonical_reference_run_ids) == 2


@pytest.mark.parametrize(
    ("path", "value"),
    (
        (("source_snapshot_after_sha256",), "0" * 64),
        (("original", "candidate_status"), "candidate_scientific_failed"),
        (("public_replay", "input_checkpoint_tree_sha256"), "0" * 64),
        (("public_replay", "numerical_identity_sha256"), "0" * 64),
        (("independent", "archived_aggregate_sha256"), "0" * 64),
        (("independent", "implementation_independent"), False),
        (("provenance_rows_sha256",), "0" * 64),
        (("final_status",), "candidate_scientific_passed"),
    ),
)
def test_pass_only_seal_rejects_substitution(
    path: tuple[str, ...],
    value: object,
) -> None:
    payload = _valid_payload().model_dump()
    target = payload
    for component in path[:-1]:
        target = target[component]
    target[path[-1]] = value

    with pytest.raises(ValidationError):
        seal.G2PostHorizonE2SealPayload.model_validate(payload)


def test_pass_only_seal_rejects_coverage_registry_and_source_reordering() -> None:
    payload = _valid_payload().model_dump()
    payload["original"]["canonical_run_ids"] = payload["original"]["canonical_run_ids"][:-1]
    with pytest.raises(ValidationError):
        seal.G2PostHorizonE2SealPayload.model_validate(payload)

    payload = _valid_payload().model_dump()
    registry = list(payload["observable_registry"])
    registry[0], registry[1] = registry[1], registry[0]
    payload["observable_registry"] = tuple(registry)
    with pytest.raises(ValidationError, match="dependency graph"):
        seal.G2PostHorizonE2SealPayload.model_validate(payload)

    payload = _valid_payload().model_dump()
    source_files = list(payload["source_files"])
    source_files[0], source_files[1] = source_files[1], source_files[0]
    payload["source_files"] = tuple(source_files)
    with pytest.raises(ValidationError):
        seal.G2PostHorizonE2SealPayload.model_validate(payload)


def test_seal_digest_rejects_payload_tampering() -> None:
    sealed = seal.sign_e2_seal(_valid_payload())
    payload = sealed.model_dump()
    payload["seal_sha256"] = "0" * 64

    with pytest.raises(ValidationError, match="digest"):
        seal.G2PostHorizonE2Seal.model_validate(payload)


def test_seal_publication_is_fsynced_strict_and_no_replace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = (tmp_path / "seal.json").absolute()
    sealed = seal.sign_e2_seal(_valid_payload())
    paths = seal.G2SealInputPaths(
        original_directory=(tmp_path / "original").absolute(),
        replay_directory=(tmp_path / "replay").absolute(),
        independent_directory=(tmp_path / "independent").absolute(),
        output_file=output,
    )
    monkeypatch.setattr(seal, "build_e2_seal", lambda _paths: sealed)
    monkeypatch.setattr(primary, "require_source_authorization_unchanged", lambda _auth: True)

    assert seal.create_and_publish_e2_seal(paths) == sealed

    loaded = seal.G2PostHorizonE2Seal.model_validate_json(output.read_bytes(), strict=True)
    assert loaded == sealed
    with pytest.raises(seal.G2SealError, match="not publishable"):
        seal.create_and_publish_e2_seal(paths)
    assert seal.G2PostHorizonE2Seal.model_validate_json(output.read_bytes(), strict=True) == sealed


def test_seal_publication_rejects_destination_race(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = (tmp_path / "seal.json").absolute()
    sealed = seal.sign_e2_seal(_valid_payload())
    paths = seal.G2SealInputPaths(
        original_directory=(tmp_path / "original").absolute(),
        replay_directory=(tmp_path / "replay").absolute(),
        independent_directory=(tmp_path / "independent").absolute(),
        output_file=output,
    )
    original = primary._rename_noreplace
    monkeypatch.setattr(seal, "build_e2_seal", lambda _paths: sealed)
    monkeypatch.setattr(primary, "require_source_authorization_unchanged", lambda _auth: True)

    def race(source: Path, destination: Path) -> None:
        destination.write_bytes(b"racer")
        original(source, destination)

    monkeypatch.setattr(primary, "_rename_noreplace", race)

    with pytest.raises(FileExistsError):
        seal.create_and_publish_e2_seal(paths)

    assert output.read_bytes() == b"racer"


def test_seal_reloads_inputs_after_staging_and_before_publication(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first = seal.sign_e2_seal(_valid_payload())
    changed_payload = _valid_payload().model_copy(
        update={
            "independent": _valid_payload().independent.model_copy(
                update={"recomputed_aggregate_sha256": "0" * 64}
            )
        }
    )
    second = seal.sign_e2_seal(changed_payload)
    paths = seal.G2SealInputPaths(
        original_directory=(tmp_path / "original").absolute(),
        replay_directory=(tmp_path / "replay").absolute(),
        independent_directory=(tmp_path / "independent").absolute(),
        output_file=(tmp_path / "seal.json").absolute(),
    )
    artifacts = iter((first, second))
    monkeypatch.setattr(seal, "build_e2_seal", lambda _paths: next(artifacts))

    with pytest.raises(seal.G2SealError, match="changed before"):
        seal.create_and_publish_e2_seal(paths)

    assert not paths.output_file.exists()


def test_seal_rejects_output_contained_by_any_input_tree(tmp_path: Path) -> None:
    original = (tmp_path / "original").absolute()

    with pytest.raises(ValidationError, match="outside every evidence tree"):
        seal.G2SealInputPaths(
            original_directory=original,
            replay_directory=(tmp_path / "replay").absolute(),
            independent_directory=(tmp_path / "independent").absolute(),
            output_file=original / "seal.json",
        )


def test_seal_source_authorization_is_reconstructed_from_payload() -> None:
    sealed = seal.sign_e2_seal(_valid_payload())
    assert seal._authorization_from_seal(sealed) == _source_authorization()

    payload = sealed.model_dump()
    payload["payload"]["source_snapshot_after_sha256"] = "0" * 64
    with pytest.raises(ValidationError):
        seal.G2PostHorizonE2Seal.model_validate(payload)


def test_fsync_failure_removes_unusable_success_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sealed = seal.sign_e2_seal(_valid_payload())
    paths = seal.G2SealInputPaths(
        original_directory=(tmp_path / "original").absolute(),
        replay_directory=(tmp_path / "replay").absolute(),
        independent_directory=(tmp_path / "independent").absolute(),
        output_file=(tmp_path / "seal.json").absolute(),
    )
    monkeypatch.setattr(seal, "build_e2_seal", lambda _paths: sealed)
    monkeypatch.setattr(primary, "require_source_authorization_unchanged", lambda _auth: True)
    monkeypatch.setattr(
        primary,
        "_fsync_directory",
        lambda _path: (_ for _ in ()).throw(OSError("fsync failed")),
    )

    with pytest.raises(OSError, match="fsync failed"):
        seal.create_and_publish_e2_seal(paths)

    assert not paths.output_file.exists()


def test_infrastructure_invalid_is_durable_and_never_scientific(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths = seal.G2SealInputPaths(
        original_directory=(tmp_path / "original").absolute(),
        replay_directory=(tmp_path / "replay").absolute(),
        independent_directory=(tmp_path / "independent").absolute(),
        output_file=(tmp_path / "seal.json").absolute(),
    )
    monkeypatch.setattr(seal, "_optional_source_snapshot", lambda _path: None)
    monkeypatch.setattr(seal, "_optional_primary_tree", lambda _path: None)
    monkeypatch.setattr(seal, "_optional_independent_tree", lambda _path: None)

    artifact = seal.publish_seal_infrastructure_invalid(
        paths,
        ("g2-post-horizon-e2-seal",),
        seal.G2SealError("independent archive changed"),
        1.0,
    )

    destination = tmp_path / "seal.json.infrastructure-invalid.json"
    loaded = seal.G2SealInfrastructureInvalid.model_validate_json(
        destination.read_bytes(), strict=True
    )
    assert loaded == artifact
    assert loaded.payload.status == "infrastructure_invalid"
    assert "final_status" not in loaded.model_dump_json()
    assert "evidence_tier" not in loaded.model_dump_json()
