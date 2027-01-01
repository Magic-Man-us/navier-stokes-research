from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b256_horizontal_mean_source_provenance as b256


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b256.B256HorizontalMeanSourceProvenanceReport.model_validate_json(
        b256.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b256.build_b256_horizontal_mean_source_provenance()

    assert persisted == rebuilt
    assert b256.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b256.PAYLOAD_SHA256


def test_projected_equation_and_reynolds_sign_are_frozen() -> None:
    report = b256.build_b256_horizontal_mean_source_provenance()
    equation = report.payload.equation

    assert equation.reynolds_source == "R_w=(Pi_x*N(w))_1=-Pi_x(w*grad*w1)"
    assert equation.projected_stationary_equation == (
        "P_0*G=R_w+beta*(lambda(v)-5/2)*G"
    )
    assert equation.required_source_provenance == (
        "R_w+beta*(lambda(v)-5/2)*G=beta*D_0*f"
    )


def test_required_flux_coefficients_are_exact_and_poloidal() -> None:
    flux = b256.build_b256_horizontal_mean_source_provenance().payload.flux

    assert flux.positive_frequency_one_real.as_fraction() == 0
    assert flux.positive_frequency_one_imaginary.as_fraction() == Fraction(
        3,
        400_000_000,
    )
    assert flux.positive_frequency_two_real.as_fraction() == 0
    assert flux.positive_frequency_two_imaginary.as_fraction() == Fraction(
        3,
        800_000_000,
    )
    assert flux.zero_vertical_component_scope == (
        "if_entire_nonzero_x_remainder_has_w3_identically_zero"
    )
    assert flux.under_scope_required_horizontal_mean_source_impossible


def test_conditional_support_union_has_no_horizontal_mean_streamwise_source() -> None:
    payload = b256.build_b256_horizontal_mean_source_provenance().payload
    support = payload.support

    assert support.target_full_support == (
        (0, 0, -2),
        (0, 0, -1),
        (0, 0, 1),
        (0, 0, 2),
    )
    assert support.b220_zero_x_streamwise_transverse_support == ((0, -2), (0, 2))
    assert all(
        mode != (0, 0)
        for mode in support.conditional_support_union_possible_nonzero_transverse_support
    )
    assert support.conditional_support_union_fully_horizontal_mean_streamwise_source_absent
    assert payload.truth.b233_response_with_audited_support_union_excluded_in_b214_ball


def test_rayleigh_and_residual_lower_bound_are_exact() -> None:
    residual = b256.build_b256_horizontal_mean_source_provenance().payload.residual

    assert b256.rayleigh_shift_upper(Fraction(1, 10)) == Fraction(67, 162)
    assert residual.spectral_correction_norm_factor.as_fraction() == Fraction(737, 1620)
    assert residual.projected_residual_lower_factor.as_fraction() == Fraction(1693, 1620)
    assert residual.projected_residual_l2_lower.as_fraction() == Fraction(
        1693,
        162_000_000_000,
    )
    assert residual.projected_residual_l2_lower.as_fraction() > Fraction(1, 10**8)


def test_dependency_support_residual_and_truth_tampering_fail_closed() -> None:
    report = b256.build_b256_horizontal_mean_source_provenance()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b218_proof_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b256.B256HorizontalMeanSourceProvenanceReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    support_tampered = report.model_dump()
    support_tampered["payload"]["support"][
        "conditional_support_union_possible_nonzero_transverse_support"
    ] = ((0, 0), (0, -2), (0, -1), (0, 1), (0, 2), (0, 3))
    with pytest.raises(ValueError, match="conditional support union drifted"):
        b256.B256HorizontalMeanSourceProvenanceReport.model_validate(
            support_tampered,
            strict=True,
        )

    residual_tampered = report.model_dump()
    residual_tampered["payload"]["residual"]["projected_residual_lower_factor"] = {
        "numerator": 1,
        "denominator": 1,
    }
    with pytest.raises(ValueError, match="residual lower factor drifted"):
        b256.B256HorizontalMeanSourceProvenanceReport.model_validate(
            residual_tampered,
            strict=True,
        )

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["arbitrary_poloidal_extension_excluded"] = True
    with pytest.raises(ValueError):
        b256.B256HorizontalMeanSourceProvenanceReport.model_validate(
            truth_tampered,
            strict=True,
        )


def test_proof_path_has_no_floating_or_opaque_linear_algebra() -> None:
    source = Path(b256.__file__).read_text(encoding="utf-8")

    assert "numpy" not in source
    assert "np." not in source
    assert "float(" not in source
    assert "linalg" not in source
    assert hashlib.sha256(b256.PLAN_PATH.read_bytes()).hexdigest() == b256.PLAN_SHA256
    assert hashlib.sha256(b256.PROOF_PATH.read_bytes()).hexdigest() == b256.PROOF_SHA256
