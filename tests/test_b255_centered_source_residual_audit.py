from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b255_centered_source_residual_audit as b255


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b255.B255CenteredSourceResidualAuditReport.model_validate_json(
        b255.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b255.build_b255_centered_source_residual_audit()

    assert persisted == rebuilt
    assert b255.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b255.PAYLOAD_SHA256


def test_centered_base_and_source_coefficients_are_exact() -> None:
    base = b255.base_shear_coefficients()
    diffused = b255.apply_frozen_diffusion(base)
    source = b255.centered_source_coefficients()

    assert base[(0, -1)] == base[(0, 1)] == Fraction(-1, 2)
    assert base[(0, -2)] == base[(0, 2)] == Fraction(1, 2)
    assert set(source) == set(b255.SOURCE_SUPPORT)
    assert all(value == Fraction(3, 4) for value in diffused.values())
    assert all(value == Fraction(3, 400_000_000) for value in source.values())
    assert sum(source.values(), start=Fraction()) == Fraction(3, 100_000_000)


def test_exact_norm_and_low_high_split() -> None:
    report = b255.build_b255_centered_source_residual_audit()
    source = report.payload.source

    assert source.base_l2_norm_squared.as_fraction() == 1
    assert source.base_h2_norm_squared.as_fraction() == Fraction(29, 2)
    assert source.d_base_l2_norm_squared.as_fraction() == Fraction(9, 4)
    assert source.source_l2_norm.as_fraction() == Fraction(3, 200_000_000)
    assert source.source_l2_norm_squared.as_fraction() == Fraction(9, 4 * 10**16)
    assert source.low_source_l2_norm_squared == source.high_source_l2_norm_squared


def test_correction_and_full_field_residuals_remain_distinct() -> None:
    report = b255.build_b255_centered_source_residual_audit()
    residual = report.payload.residual

    assert residual.correction_residual == (
        "N_str-beta*D*(G-f)=beta*D*f-P_beta*G"
    )
    assert residual.full_field_residual == "N_str-beta*D*G=-P_beta*G"
    assert residual.exact_b233_response_full_field_residual == "-beta*D*f"
    assert residual.exact_b233_response_full_field_residual_l2_norm.as_fraction() > 0
    assert residual.fixed_profile_x_independent_nonzero_streamwise_field_excluded


def test_truth_boundary_rejects_stationary_and_clay_promotions() -> None:
    report = b255.build_b255_centered_source_residual_audit()
    tampered = report.model_dump()
    tampered["payload"]["truth"]["stationary_root_constructed"] = True

    with pytest.raises(ValueError):
        b255.B255CenteredSourceResidualAuditReport.model_validate(tampered, strict=True)

    assert not report.payload.truth.selected_centered_response_enclosed
    assert not report.payload.truth.complete_stationary_residual_closed
    assert not report.payload.truth.navier_stokes_regularity_proved
    assert not report.payload.truth.clay_problem_solved


def test_dependency_and_source_sign_tampering_fail_closed() -> None:
    report = b255.build_b255_centered_source_residual_audit()
    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b233_proof_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b255.B255CenteredSourceResidualAuditReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    source_tampered = report.model_dump()
    source_tampered["payload"]["source"]["base_frequency_one_coefficient"] = {
        "numerator": 1,
        "denominator": 2,
    }
    with pytest.raises(ValueError, match="first-harmonic sign drifted"):
        b255.B255CenteredSourceResidualAuditReport.model_validate(
            source_tampered,
            strict=True,
        )


def test_proof_path_contains_no_floating_or_opaque_linear_algebra() -> None:
    source = Path(b255.__file__).read_text(encoding="utf-8")

    assert "numpy" not in source
    assert "np." not in source
    assert "float(" not in source
    assert "linalg" not in source
    assert hashlib.sha256(b255.PLAN_PATH.read_bytes()).hexdigest() == b255.PLAN_SHA256
    assert hashlib.sha256(b255.PROOF_PATH.read_bytes()).hexdigest() == b255.PROOF_SHA256
