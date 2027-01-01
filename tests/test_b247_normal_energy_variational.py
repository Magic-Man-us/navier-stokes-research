from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b247_normal_energy_variational as b247

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research/runs/b247-normal-energy-variational/b247-report.json"


def test_persisted_certificate_reconstructs_exactly() -> None:
    built = b247.build_b247_normal_energy_variational()
    persisted = b247.B247NormalEnergyVariationalReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == (
        "NORMAL_ENERGY_VARIATIONAL_THEOREM_PROVED_SAMPLED_CANDIDATE_NONDIRECTED"
    )
    assert persisted.payload_sha256 == (
        "b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61"
    )
    assert hashlib.sha256(REPORT_PATH.read_bytes()).hexdigest() == (
        "94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529"
    )


def test_every_direct_dependency_is_sealed() -> None:
    dependencies = b247.build_b247_normal_energy_variational().payload.dependencies

    assert dependencies.b233_source_sha256 == (
        "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
    )
    assert dependencies.b246_source_sha256 == (
        "09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131"
    )
    assert dependencies.b246_report_sha256 == (
        "6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4"
    )
    assert dependencies.b246_payload_sha256 == (
        "a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5"
    )
    assert dependencies.b246_commit == "9271de6f30d1c16efc3efe2877ac159e62308553"
    assert dependencies.proof_sha256 == (
        "323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5"
    )

    theorem = b247.build_b247_normal_energy_variational().payload.theorem
    assert theorem.feshbach_operator == ("F=beta*D_P-P*A_q*P+f_star*(beta*I-T)^-1*f")
    assert theorem.low_low_transport == ("P*A_q*P_is_skew_adjoint_and_has_zero_Hermitian_part")


def test_exact_counterexample_reconstructs_normal_energy_and_residual_gap() -> None:
    example = b247.build_b247_normal_energy_variational().payload.exact_counterexample
    transport = b247._fraction_matrix(example.transport_rows)
    source = b247._fraction_vector(example.source)
    trial = b247._fraction_vector(example.first_trial)
    normal = b247._fraction_matrix(example.normal_rows)

    assert b247._matrix_transpose(transport) == b247._matrix_scale(transport, Fraction(-1))
    assert normal == ((Fraction(5), Fraction(0)), (Fraction(0), Fraction(5)))
    assert b247._dot(trial, b247._matrix_vector(transport, trial)) == 0
    assert example.naive_first_correction.as_fraction() == 1
    assert example.naive_full_correction.as_fraction() == Fraction(2, 5)
    assert example.variational_first_correction.as_fraction() == Fraction(1, 5)
    assert example.variational_full_correction.as_fraction() == Fraction(2, 5)

    residual = b247._fraction_vector(example.correct_normal_residual)
    assert residual == (Fraction(0), Fraction(1))
    assert b247._dot(trial, residual) == 0
    assert example.exact_residual_gap.as_fraction() == Fraction(1, 5)
    assert (
        example.variational_full_correction.as_fraction()
        - example.variational_first_correction.as_fraction()
        == example.exact_residual_gap.as_fraction()
    )
    assert source == (Fraction(1), Fraction(1))


def test_wrong_residual_sign_fails_the_normal_equation() -> None:
    example = b247.build_b247_normal_energy_variational().payload.exact_counterexample
    trial = b247._fraction_vector(example.first_trial)
    wrong = b247._fraction_vector(example.wrong_sign_residual)

    assert wrong == (Fraction(8, 5), Fraction(1))
    assert b247._dot(trial, wrong) == Fraction(8, 5)


def test_exact_block_schur_enrichment_gain_reconstructs() -> None:
    example = b247.build_b247_normal_energy_variational().payload.exact_counterexample
    normal = b247._fraction_matrix(example.normal_rows)
    source = b247._fraction_vector(example.source)
    trial = b247._fraction_vector(example.first_trial)
    residual = b247._fraction_vector(example.correct_normal_residual)

    metric = b247._dot(trial, b247._matrix_vector(normal, trial))
    cross_metric = b247._dot(trial, b247._matrix_vector(normal, residual))
    new_metric = b247._dot(residual, b247._matrix_vector(normal, residual))
    old_cross = b247._dot(trial, source)
    new_cross = b247._dot(residual, source)
    schur_complement = new_metric - cross_metric**2 / metric
    reduced_cross = new_cross - cross_metric * old_cross / metric
    gain = reduced_cross**2 / schur_complement

    assert metric == 5
    assert cross_metric == 0
    assert schur_complement == 5
    assert reduced_cross == 1
    assert gain == Fraction(1, 5)
    assert example.variational_first_correction.as_fraction() + gain == (
        example.variational_full_correction.as_fraction()
    )


def test_naive_projection_manufactures_a_false_positive() -> None:
    example = b247.build_b247_normal_energy_variational().payload.exact_counterexample

    assert example.low_term.as_fraction() == Fraction(-1, 2)
    assert example.false_naive_lower_value.as_fraction() == Fraction(1, 2)
    assert example.exact_lower_value.as_fraction() == Fraction(-1, 10)
    assert example.false_naive_lower_value.as_fraction() > 0
    assert example.exact_lower_value.as_fraction() < 0


def test_sampled_candidate_is_monotone_and_explicitly_nondirected() -> None:
    candidate = b247.build_b247_normal_energy_variational().payload.sampled_candidate
    counts = tuple(row.trial_column_count for row in candidate.targeted_rows)
    minima = tuple(row.minimum_lower_eigenvalue for row in candidate.targeted_rows)

    assert counts == (152, 153, 154, 155, 156, 157)
    assert minima == pytest.approx(
        (
            -3.58672274e-9,
            -2.74763272e-9,
            -1.94023735e-9,
            -1.14505948e-9,
            -4.56190991e-10,
            1.39342520e-10,
        )
    )
    assert all(right > left for left, right in pairwise(minima))
    assert candidate.final_positive_margin == pytest.approx(1.39342520e-10)
    assert candidate.output_truncated_between_transport_actions
    assert not candidate.exterior_reentry_analytically_enclosed
    assert not candidate.normal_metric_directed
    assert not candidate.final_low_matrix_directed
    assert not candidate.numerical_replay_artifact_sealed
    assert not candidate.candidate_used_as_proof


def test_certificate_rejects_counterexample_and_digest_cotampering() -> None:
    report = b247.build_b247_normal_energy_variational()
    tampered = report.model_dump()
    tampered["payload"]["exact_counterexample"]["normal_rows"] = (
        (
            {"numerator": 4, "denominator": 1},
            {"numerator": 0, "denominator": 1},
        ),
        (
            {"numerator": 0, "denominator": 1},
            {"numerator": 5, "denominator": 1},
        ),
    )
    tampered["payload_sha256"] = hashlib.sha256(
        report.payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="normal operator drifted"):
        b247.B247NormalEnergyVariationalReport.model_validate(tampered, strict=True)

    digest_tampered = report.model_dump()
    digest_tampered["payload_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="report digest does not reconstruct"):
        b247.B247NormalEnergyVariationalReport.model_validate(digest_tampered, strict=True)


def test_frozen_payload_identity_rejects_coherent_scout_cotampering() -> None:
    report = b247.build_b247_normal_energy_variational()
    candidate = report.payload.sampled_candidate
    changed_last = candidate.targeted_rows[-1].model_copy(
        update={"minimum_lower_eigenvalue": 1.4e-10}
    )
    changed_candidate = candidate.model_copy(
        update={
            "targeted_rows": (*candidate.targeted_rows[:-1], changed_last),
            "final_positive_margin": 1.4e-10,
        }
    )
    changed_payload = b247.B247Payload.model_construct(
        dependencies=report.payload.dependencies,
        theorem=report.payload.theorem,
        exact_counterexample=report.payload.exact_counterexample,
        sampled_candidate=changed_candidate,
        truth=report.payload.truth,
    )
    tampered = report.model_dump()
    tampered["payload"] = changed_payload.model_dump()
    tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="frozen payload identity drifted"):
        b247.B247NormalEnergyVariationalReport.model_validate(tampered, strict=True)


def test_certificate_rejects_dependency_and_theorem_statement_drift() -> None:
    report = b247.build_b247_normal_energy_variational().model_dump()
    report["payload"]["dependencies"]["b246_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b247.B247NormalEnergyVariationalReport.model_validate(report, strict=True)

    report = b247.build_b247_normal_energy_variational().model_dump()
    report["payload"]["theorem"]["full_high_to_high_tail_norm_required"] = True
    with pytest.raises(ValidationError):
        b247.B247NormalEnergyVariationalReport.model_validate(report, strict=True)


def test_strict_schema_and_truth_boundary_stop_before_kernel_claim() -> None:
    report = b247.build_b247_normal_energy_variational()
    missing = report.model_dump()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b247.B247NormalEnergyVariationalReport.model_validate(missing, strict=True)

    extra = report.model_dump()
    extra["claim"] = "Clay solved"
    with pytest.raises(ValidationError):
        b247.B247NormalEnergyVariationalReport.model_validate(extra, strict=True)

    truth = report.payload.truth
    assert truth.normal_energy_hermitian_identity_proved
    assert truth.finite_trial_loewner_lower_bound_proved
    assert truth.nested_trial_monotonicity_proved
    assert truth.exact_normal_residual_gap_proved
    assert truth.naive_first_order_galerkin_monotonicity_disproved
    assert not truth.full_high_to_high_eta_required_by_b247_gate
    assert truth.unsealed_sampled_binary64_candidate_observed_positive
    assert not truth.sampled_binary64_candidate_directed
    assert not truth.exterior_reentry_enclosed
    assert not truth.intended_profile_action_tails_directed
    assert not truth.exact_current_profile_lower_matrix_positive
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
