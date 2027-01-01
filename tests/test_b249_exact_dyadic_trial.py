from __future__ import annotations

import hashlib

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b249_exact_dyadic_trial as b249


def test_persisted_report_reconstructs_exactly() -> None:
    built = b249.build_b249_exact_dyadic_trial()
    persisted = b249.B249ExactDyadicTrialReport.model_validate_json(
        b249.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "EXACT_DYADIC_TRIAL_FROZEN_NONDIRECTED_REPLAY_POSITIVE"
    assert persisted.payload_sha256 == (
        "071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7"
    )
    assert hashlib.sha256(b249.REPORT_PATH.read_bytes()).hexdigest() == (
        "c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043"
    )


def test_archive_identity_and_exact_decode_are_frozen() -> None:
    report = b249.build_b249_exact_dyadic_trial()
    archive = report.payload.archive
    decoded, modes = b249._decoded_trial()

    assert archive.byte_count == 86_628_830
    assert archive.archive_sha256 == (
        "cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688"
    )
    assert archive.quantized_sha256 == (
        "a692eba6cf34b988acb99a41614e099b581e4075b941d45a10de53ff42cffa80"
    )
    assert archive.scale_exponents_sha256 == (
        "1d0480e80d5809fef006a6d508afe49a5b67901cdc953dd970b593e46c2294bd"
    )
    assert archive.modes_sha256 == (
        "eb90b8c4da1d476e1decd43a6978a48beb9a53462e425a9e5689d051a32942d7"
    )
    assert archive.nonzero_modes_sha256 == (
        "366dbd7d5029347c58135ba024926ee890fe96618d857a2cc410151bbb5bb6be"
    )
    assert archive.decoded_c_order_sha256 == (
        "de840287dce8a47e94ec86366736ff25ebdb3e22f7c7ecdfa14c96a0bdffd700"
    )
    assert decoded.shape == (271_616, 153)
    assert decoded.dtype == np.dtype("<c8")
    assert modes.shape == (271_616, 2)
    assert modes.dtype == np.dtype("<i8")
    assert archive.nonzero_trial_rows == 215_072
    assert archive.zero_trial_rows == 56_544
    assert b249._ambient_census_is_complete(modes)


def test_dependency_and_representation_contracts_are_explicit() -> None:
    payload = b249.build_b249_exact_dyadic_trial().payload
    dependencies = payload.dependencies
    representation = payload.representation

    assert dependencies.b233_source_sha256 == (
        "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
    )
    assert dependencies.b234_source_sha256 == (
        "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
    )
    assert dependencies.b235_source_sha256 == (
        "3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c"
    )
    assert dependencies.b241_source_sha256 == (
        "486ea0332c981b2a280ef50818a2ac74001443913985a5b6201daa7c987868bb"
    )
    assert dependencies.b245_source_sha256 == (
        "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"
    )
    assert dependencies.b245_report_sha256 == (
        "4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a"
    )
    assert dependencies.b245_payload_sha256 == (
        "df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af"
    )
    assert dependencies.b248_source_sha256 == (
        "424740e9fc534a7ea133bccc45cd16f272829e017ccd268f9fe63bbbf3d7e083"
    )
    assert dependencies.b248_report_sha256 == (
        "2ed9940cfaef5772d0d8f7142a1aa2896c10ee950ba3ef0d53aef010695ebb33"
    )
    assert dependencies.b248_payload_sha256 == (
        "3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa"
    )
    assert dependencies.proof_sha256 == (
        "ab9d0ac9c11dc4a7e55a3e8643acae26f8dde8d5033732936d15bfd73b86966c"
    )
    assert representation.normative_trial == "unnormalized_U"
    assert representation.every_component_exact_dyadic
    assert representation.decoded_complex64_exact
    assert representation.archive_identity_proved
    assert representation.exact_support_containment_proved
    assert not representation.trial_injectivity_proved
    assert representation.b247_unnormalized_metric == (
        "M_U=beta^2*U_star*D_Q*U+(A_q*U)_star*D_Q^-1*(A_q*U)"
    )


def test_nondirected_candidate_replay_record_passes_its_survival_gate() -> None:
    replay = b249.build_b249_exact_dyadic_trial().payload.replay

    assert replay.metric_minimum_eigenvalue == pytest.approx(0.978904333744135)
    assert replay.metric_maximum_eigenvalue == pytest.approx(1.0231588314618807)
    assert replay.metric_gershgorin_lower == pytest.approx(0.8224523960614185)
    assert replay.metric_condition == pytest.approx(1.0452081947052785)
    assert replay.source_cross_norm == pytest.approx(13.80460875143927)
    assert replay.solve_residual == pytest.approx(3.2875263528439706e-17)
    assert replay.lower_eigenvalues[0] == pytest.approx(1.3245012774002082e-10)
    assert replay.survival_gate == pytest.approx(1.2e-10)
    assert replay.lower_eigenvalues[0] >= replay.survival_gate
    assert replay.candidate_gate_passed
    assert not replay.predecessor_trial_persisted
    assert not replay.quantization_transition_replayable
    assert replay.process_swap_count == 0


def test_repository_owned_nondirected_replay_matches_record() -> None:
    report = b249.build_b249_exact_dyadic_trial()
    observed = b249.replay_nondirected()

    assert b249._replay_matches_recorded(observed, report.payload.replay)


def test_analytic_preflight_remains_explicitly_nondirected() -> None:
    preflight = b249.build_b249_exact_dyadic_trial().payload.analytic_preflight

    assert preflight.action_error == pytest.approx(6.61210183731466e-8)
    assert preflight.source_cross_error == pytest.approx(7.118337763113758e-8)
    assert preflight.metric_error == pytest.approx(1.3376456214038394e-7)
    assert preflight.total_analytic_contribution == pytest.approx(2.860933637114044e-13)
    assert preflight.remaining_half_margin_finite_budget == pytest.approx(6.593897050629901e-11)
    assert not preflight.basis_norms_directed
    assert not preflight.analytic_bridge_certified


def test_truth_boundary_stops_before_injectivity_or_kernel_claim() -> None:
    truth = b249.build_b249_exact_dyadic_trial().payload.truth

    assert truth.exact_dyadic_trial_archive_persisted
    assert truth.ambient_mode_census_proved
    assert truth.exact_nonzero_support_containment_proved
    assert not truth.historical_b248_trial_reconstructed
    assert truth.finite_head_replay_observed_positive
    assert not truth.finite_head_replay_directed
    assert not truth.exact_trial_injectivity_proved
    assert not truth.analytic_profile_action_gram_directed
    assert not truth.exact_current_profile_lower_matrix_positive
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


def test_report_rejects_dependency_archive_and_numerical_cotampering() -> None:
    report = b249.build_b249_exact_dyadic_trial()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b248_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b249.B249ExactDyadicTrialReport.model_validate(dependency_tampered, strict=True)

    archive_tampered = report.model_dump()
    archive_tampered["payload"]["archive"]["decoded_c_order_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="exact trial archive identity drifted"):
        b249.B249ExactDyadicTrialReport.model_validate(archive_tampered, strict=True)

    replay = report.payload.replay
    changed_replay = replay.model_copy(
        update={
            "lower_eigenvalues": (
                replay.lower_eigenvalues[0] + 1e-12,
                *replay.lower_eigenvalues[1:],
            )
        }
    )
    changed_payload = report.payload.model_copy(update={"replay": changed_replay})
    numerical_tampered = report.model_dump()
    numerical_tampered["payload"] = changed_payload.model_dump()
    numerical_tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="frozen payload identity drifted"):
        b249.B249ExactDyadicTrialReport.model_validate(numerical_tampered, strict=True)


def test_strict_schema_rejects_missing_and_extra_fields() -> None:
    report = b249.build_b249_exact_dyadic_trial()
    missing = report.model_dump()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b249.B249ExactDyadicTrialReport.model_validate(missing, strict=True)

    extra = report.model_dump()
    extra["claim"] = "directed positivity"
    with pytest.raises(ValidationError):
        b249.B249ExactDyadicTrialReport.model_validate(extra, strict=True)
