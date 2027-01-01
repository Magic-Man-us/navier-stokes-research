from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b248_true_action_gram_boundary as b248

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research/runs/b248-true-action-gram-boundary/b248-report.json"


def test_persisted_checkpoint_reconstructs_exactly() -> None:
    built = b248.build_b248_true_action_gram_boundary()
    persisted = b248.B248TrueActionGramBoundaryReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == (
        "CYCLIC_TO_Z_GRAM_BOUNDARY_PROVED_FINITE_DFT_RECONNAISSANCE_NONDIRECTED"
    )
    assert persisted.payload_sha256 == (
        "3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa"
    )
    assert hashlib.sha256(REPORT_PATH.read_bytes()).hexdigest() == (
        "2ed9940cfaef5772d0d8f7142a1aa2896c10ee950ba3ef0d53aef010695ebb33"
    )


def test_every_direct_dependency_is_sealed() -> None:
    dependencies = b248.build_b248_true_action_gram_boundary().payload.dependencies

    assert dependencies.b239_source_sha256 == (
        "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"
    )
    assert dependencies.b239_report_sha256 == (
        "8a266eb3e633f86d091aa427a0367ec4fdb937bcd70c5f6bffe68a82e724ce6d"
    )
    assert dependencies.b239_mathematical_sha256 == (
        "117ae302762ee298395a4607ea50a86c13c5bfbcb9f44c54e1e4ea72cda394cb"
    )
    assert dependencies.b242_source_sha256 == (
        "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"
    )
    assert dependencies.b242_report_sha256 == (
        "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
    )
    assert dependencies.b242_payload_sha256 == (
        "2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5"
    )
    assert dependencies.b247_source_sha256 == (
        "4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17"
    )
    assert dependencies.b247_report_sha256 == (
        "94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529"
    )
    assert dependencies.b247_payload_sha256 == (
        "b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61"
    )
    assert dependencies.b247_proof_sha256 == (
        "323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5"
    )
    assert dependencies.proof_sha256 == (
        "017b0ff8e1acc619429b06a7fd5222dfe84321a62aff632a7c625bf80bd40c9d"
    )


def test_exact_rational_sentinel_proves_both_correction_signs() -> None:
    sentinel = b248.build_b248_true_action_gram_boundary().payload.exact_sentinel
    linear = b248._fraction_matrix(sentinel.linear_action_rows)
    cyclic = b248._fraction_matrix(sentinel.cyclic_action_rows)
    linear_gram = b248._matrix_multiply(b248._matrix_transpose(linear), linear)
    cyclic_gram = b248._matrix_multiply(b248._matrix_transpose(cyclic), cyclic)
    correction = b248._matrix_subtract(linear_gram, cyclic_gram)

    assert linear_gram == ((Fraction(2), Fraction(1)), (Fraction(1), Fraction(2)))
    assert cyclic_gram == ((Fraction(2), Fraction(2)), (Fraction(2), Fraction(2)))
    assert correction == ((Fraction(0), Fraction(-1)), (Fraction(-1), Fraction(0)))
    assert b248._quadratic(correction, b248._fraction_row(sentinel.positive_witness)) == 2
    assert b248._quadratic(correction, b248._fraction_row(sentinel.negative_witness)) == -2
    assert sentinel.correction_determinant.as_fraction() == -1


def test_theorem_freezes_gram_signs_and_lower_certificate_direction() -> None:
    theorem = b248.build_b248_true_action_gram_boundary().payload.theorem

    assert theorem.beta_assumption == "beta>0"
    assert theorem.normalized_transport_entry == ("+i*(m-(n/ell)*r)*hat_Q_p(r)/sqrt(d_out*d_in)")
    assert theorem.adjoint_transport_relation == (
        "B233_L_beta_transport=-T_and_has_global_factor_-i"
    )
    assert theorem.action_decomposition == "T_infinity*V=Y_cyclic+D_retained+W_exterior"
    assert theorem.retained_correction_sign == (
        "Yc_star*D+D_star*Yc+D_star*D_is_indefinite_in_general"
    )
    assert theorem.exterior_gram_sign == "W_star*W_is_positive_semidefinite"
    assert not theorem.cyclic_loewner_order_available
    assert theorem.exact_trial_metric_definition == (
        "M_infinity=beta^2*V_star*V+(T_infinity*V)_star*(T_infinity*V)"
    )
    assert theorem.metric_bracket == ("M_minus<=M_infinity<=M_plus=M_minus+epsilon_R^2*I")
    assert theorem.finite_trial_definition == ("L_V_infinity=beta*(D_P+C_V_star*M_infinity^-1*C_V)")
    assert theorem.finite_trial_bracket == (
        "beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=beta*(D_P+C_V_star*M_minus^-1*C_V)"
    )
    assert theorem.lower_certificate_direction == (
        "beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=Herm(F)"
    )
    assert theorem.exact_theorem_proved


def test_nondirected_reconnaissance_values_reconstruct() -> None:
    scout = b248.build_b248_true_action_gram_boundary().payload.reconnaissance
    diagnostic = scout.full_grid_diagnostic
    compact = scout.compact_trial_checkpoint

    assert scout.trial_rank == 153
    assert scout.headline_checkpoint == "hard_truncated_trial_abs_m_le_512"
    assert diagnostic.cyclic_metric_minimum_eigenvalue == pytest.approx(0.9846037172335281)
    assert diagnostic.cyclic_metric_maximum_eigenvalue == pytest.approx(1.0158225194338335)
    assert diagnostic.cyclic_lower_minimum_eigenvalue == pytest.approx(1.35639077508740517e-10)
    assert diagnostic.z_convolution_metric_minimum_eigenvalue == pytest.approx(0.9846037172350404)
    assert diagnostic.z_convolution_metric_maximum_eigenvalue == pytest.approx(1.0158225194354091)
    assert diagnostic.z_convolution_lower_minimum_eigenvalue == pytest.approx(
        1.35639077534777216e-10
    )
    assert diagnostic.lower_minimum_delta == pytest.approx(2.6036698852237091e-20)
    assert diagnostic.metric_change_spectral_norm == pytest.approx(1.8108398562988323e-10)

    assert compact.maximum_absolute_trial_vertical_frequency == 512
    assert compact.active_trial_rows == 271_616
    assert compact.compact_z_metric_minimum_eigenvalue == pytest.approx(0.984603717235040143)
    assert compact.compact_z_metric_maximum_eigenvalue == pytest.approx(1.01582251943540913)
    assert compact.compact_z_lower_minimum_eigenvalue == pytest.approx(1.35639077534495768e-10)
    assert compact.lower_minimum_delta_from_full_cyclic == pytest.approx(2.57552506488159234e-20)
    assert compact.metric_change_from_full_cyclic_spectral_norm == pytest.approx(
        1.81084087191450872e-10
    )
    assert compact.source_cross_change_spectral_norm == pytest.approx(3.06808685982528185e-19)
    assert compact.compact_z_lower_minimum_eigenvalue > compact.full_cyclic_lower_minimum_eigenvalue


def test_near_nyquist_shells_and_runtime_are_frozen_but_unsealed() -> None:
    scout = b248.build_b248_true_action_gram_boundary().payload.reconnaissance
    diagnostic = scout.full_grid_diagnostic
    compact = scout.compact_trial_checkpoint
    thresholds = tuple(
        row.absolute_vertical_frequency_strictly_above for row in diagnostic.near_nyquist_shells
    )
    norms = tuple(row.basis_shell_gram_spectral_norm for row in diagnostic.near_nyquist_shells)

    assert thresholds == (3968, 4080, 4090)
    assert norms == pytest.approx(
        (3.910694558140222e-18, 4.317140735556503e-19, 1.8393561198092262e-19)
    )
    assert diagnostic.wall_seconds == pytest.approx(382.87)
    assert diagnostic.user_cpu_seconds == pytest.approx(2304.01)
    assert diagnostic.system_cpu_seconds == pytest.approx(53.93)
    assert diagnostic.maximum_resident_kib == 56_038_628
    assert diagnostic.process_swap_count == 0
    assert diagnostic.script_sha256_abbreviation == "224f...7724"
    assert diagnostic.npz_sha256_abbreviation == "995d...ec1"
    assert not diagnostic.full_script_sha256_recorded
    assert not diagnostic.full_npz_sha256_recorded
    assert compact.wall_seconds == pytest.approx(369.63)
    assert compact.user_cpu_seconds == pytest.approx(2168.15)
    assert compact.system_cpu_seconds == pytest.approx(44.79)
    assert compact.maximum_resident_kib == 56_037_836
    assert compact.process_swap_count == 0
    assert compact.scratch_script_sha256 == (
        "895ce5eb1b40903d2317faa92f0efa1bc89f182ecd48c8d79d19ad01cc89604c"
    )
    assert compact.scratch_npz_sha256 == (
        "bdfb96d4623b087f3ed55d796e16b82d7d4a38e2afc2fc766bdaa074fa5f2cf0"
    )
    assert not scout.scratch_script_persisted
    assert not scout.scratch_npz_persisted
    assert not scout.numerical_replay_artifact_sealed
    assert not scout.calculation_directed
    assert not scout.result_used_as_proof


def test_truth_boundary_stops_before_analytic_profile_or_kernel_claim() -> None:
    truth = b248.build_b248_true_action_gram_boundary().payload.truth

    assert truth.cyclic_to_z_action_decomposition_proved
    assert truth.retained_gram_correction_indefinite_in_general
    assert truth.exterior_output_gram_positive_semidefinite
    assert truth.expanded_window_metric_upper_gives_lower_certificate
    assert truth.exact_rational_sign_sentinel_reconstructed
    assert truth.finite_dft_z_convolution_observed_positive
    assert not truth.finite_dft_z_convolution_is_intended_infinite_analytic_profile
    assert not truth.binary64_reconnaissance_directed
    assert not truth.scratch_basis_or_action_persisted
    assert not truth.numerical_replay_artifact_sealed
    assert not truth.analytic_profile_action_gram_directed
    assert not truth.exact_current_profile_lower_matrix_positive
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


def test_certificate_rejects_sentinel_and_digest_cotampering() -> None:
    report = b248.build_b248_true_action_gram_boundary()
    tampered = report.model_dump()
    tampered["payload"]["exact_sentinel"]["correction_rows"] = (
        (
            {"numerator": 0, "denominator": 1},
            {"numerator": 0, "denominator": 1},
        ),
        (
            {"numerator": 0, "denominator": 1},
            {"numerator": 0, "denominator": 1},
        ),
    )
    tampered["payload_sha256"] = hashlib.sha256(
        report.payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="Gram correction drifted"):
        b248.B248TrueActionGramBoundaryReport.model_validate(tampered, strict=True)

    digest_tampered = report.model_dump()
    digest_tampered["payload_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="report digest does not reconstruct"):
        b248.B248TrueActionGramBoundaryReport.model_validate(digest_tampered, strict=True)


def test_frozen_payload_rejects_coherent_reconnaissance_cotampering() -> None:
    report = b248.build_b248_true_action_gram_boundary()
    scout = report.payload.reconnaissance
    compact = scout.compact_trial_checkpoint
    changed_minimum = compact.full_cyclic_lower_minimum_eigenvalue + 3.0e-20
    changed_compact = compact.model_copy(
        update={
            "compact_z_lower_minimum_eigenvalue": changed_minimum,
            "lower_minimum_delta_from_full_cyclic": (
                changed_minimum - compact.full_cyclic_lower_minimum_eigenvalue
            ),
        }
    )
    changed_scout = scout.model_copy(update={"compact_trial_checkpoint": changed_compact})
    changed_payload = report.payload.model_copy(
        update={"reconnaissance": changed_scout},
    )
    tampered = report.model_dump()
    tampered["payload"] = changed_payload.model_dump()
    tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="frozen payload identity drifted"):
        b248.B248TrueActionGramBoundaryReport.model_validate(tampered, strict=True)


def test_certificate_rejects_dependency_and_theorem_drift() -> None:
    report = b248.build_b248_true_action_gram_boundary().model_dump()
    report["payload"]["dependencies"]["b247_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b248.B248TrueActionGramBoundaryReport.model_validate(report, strict=True)

    report = b248.build_b248_true_action_gram_boundary().model_dump()
    report["payload"]["theorem"]["cyclic_loewner_order_available"] = True
    with pytest.raises(ValidationError):
        b248.B248TrueActionGramBoundaryReport.model_validate(report, strict=True)


def test_strict_schema_rejects_missing_and_extra_fields() -> None:
    report = b248.build_b248_true_action_gram_boundary()
    missing = report.model_dump()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b248.B248TrueActionGramBoundaryReport.model_validate(missing, strict=True)

    extra = report.model_dump()
    extra["claim"] = "analytic profile certified"
    with pytest.raises(ValidationError):
        b248.B248TrueActionGramBoundaryReport.model_validate(extra, strict=True)
