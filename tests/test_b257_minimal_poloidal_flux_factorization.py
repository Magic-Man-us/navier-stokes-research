from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b257_minimal_poloidal_flux_factorization as b257

type ExactComplex = tuple[Fraction, Fraction]
type FullFourierMode = tuple[int, int, int]
type ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]


def _scalar_coefficients(
    evidence: tuple[b257.ScalarModeEvidence, ...],
) -> dict[FullFourierMode, ExactComplex]:
    return {entry.mode: entry.coefficient.as_exact() for entry in evidence}


def _vector_coefficients(
    evidence: tuple[b257.VectorModeEvidence, ...],
) -> dict[FullFourierMode, ExactVector]:
    return {entry.mode: entry.as_exact() for entry in evidence}


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b257.B257MinimalPoloidalFluxFactorizationReport.model_validate_json(
        b257.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b257.build_b257_minimal_poloidal_flux_factorization()

    assert persisted == rebuilt
    assert b257.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b257.PAYLOAD_SHA256


def test_six_mode_candidate_is_exact_real_and_divergence_free() -> None:
    candidate = b257.build_b257_minimal_poloidal_flux_factorization().payload.candidate
    coefficients = _scalar_coefficients(
        candidate.positive_streamfunction_coefficients_over_amplitude
    )

    assert candidate.beta.as_fraction() == Fraction(1, 10**8)
    assert candidate.amplitude_squared.as_fraction() == Fraction(27, 1_600_000_000)
    assert coefficients == {
        (1, 0, 0): (Fraction(1), Fraction()),
        (1, 0, 1): (Fraction(-1, 6), Fraction(-1, 2)),
        (1, 0, 2): (Fraction(), Fraction(-1, 9)),
    }
    assert candidate.signed_velocity_support == b257.SIGNED_VELOCITY_SUPPORT
    assert candidate.real_mean_zero_and_pi_x_zero
    assert candidate.divergence_free_mode_by_mode


def test_horizontal_flux_matches_the_b256_target_exactly() -> None:
    flux = b257.build_b257_minimal_poloidal_flux_factorization().payload.flux
    coefficients = _scalar_coefficients(flux.coefficients_over_beta)

    assert flux.target_scope == "fixed_lambda_equals_5/2"
    assert coefficients == {
        (0, 0, -2): (Fraction(), Fraction(-3, 8)),
        (0, 0, -1): (Fraction(), Fraction(-3, 4)),
        (0, 0, 0): (Fraction(-49, 48), Fraction()),
        (0, 0, 1): (Fraction(), Fraction(3, 4)),
        (0, 0, 2): (Fraction(), Fraction(3, 8)),
    }
    assert flux.differentiated_target.endswith("=beta*D_0*f")


def test_raw_and_projected_positive_coefficients_are_exact() -> None:
    quadratic = b257.build_b257_minimal_poloidal_flux_factorization().payload.quadratic
    raw = _vector_coefficients(quadratic.positive_raw_coefficients_over_beta)
    projected = _vector_coefficients(
        quadratic.positive_projected_coefficients_over_beta
    )
    zero = (Fraction(), Fraction())

    assert raw == {
        (0, 0, 1): (
            (Fraction(3, 4), Fraction()),
            zero,
            (Fraction(-13, 8), Fraction(3, 8)),
        ),
        (0, 0, 2): (
            (Fraction(3, 4), Fraction()),
            zero,
            (Fraction(-3, 4), Fraction()),
        ),
        (2, 0, 1): (
            (Fraction(-27, 32), Fraction(9, 32)),
            zero,
            zero,
        ),
        (2, 0, 2): ((Fraction(-3, 4), Fraction()), zero, zero),
        (2, 0, 3): (
            (Fraction(1, 32), Fraction(3, 32)),
            zero,
            zero,
        ),
    }
    assert projected == {
        (0, 0, 1): ((Fraction(3, 4), Fraction()), zero, zero),
        (0, 0, 2): ((Fraction(3, 4), Fraction()), zero, zero),
        (2, 0, 1): (
            (Fraction(-27, 160), Fraction(9, 160)),
            zero,
            (Fraction(27, 80), Fraction(-9, 80)),
        ),
        (2, 0, 2): (
            (Fraction(-3, 8), Fraction()),
            zero,
            (Fraction(3, 8), Fraction()),
        ),
        (2, 0, 3): (
            (Fraction(9, 416), Fraction(27, 416)),
            zero,
            (Fraction(-3, 208), Fraction(-9, 208)),
        ),
    }


def test_complete_output_support_and_absences_are_frozen() -> None:
    quadratic = b257.build_b257_minimal_poloidal_flux_factorization().payload.quadratic

    assert quadratic.complete_projected_support == b257.PROJECTED_OUTPUT_SUPPORT
    assert quadratic.collateral_projected_support == b257.COLLATERAL_OUTPUT_SUPPORT
    assert quadratic.explicitly_absent_modes == (
        (0, 0, 0),
        (2, 0, 0),
        (2, 0, 4),
    )
    assert quadratic.target_coefficients_equal_three_beta_over_four


def test_support_minimality_and_exact_linear_witness_are_scoped() -> None:
    payload = b257.build_b257_minimal_poloidal_flux_factorization().payload
    minimality = payload.minimality
    boundary = payload.linear_boundary

    assert minimality.positive_representative_lower_bound == 3
    assert minimality.signed_support_lower_bound == 6
    assert minimality.candidate_signed_support_count == 6
    assert not minimality.minimal_norm_claimed
    assert not minimality.minimal_collateral_claimed
    assert boundary.witness_mode == (1, 0, 4)
    assert boundary.witness_coefficient_over_amplitude.as_exact() == (
        (Fraction(), Fraction(-2, 153)),
        (Fraction(), Fraction()),
        (Fraction(), Fraction(1, 306)),
    )
    assert not boundary.bare_candidate_stationary_for_any_scalar_lambda
    assert not boundary.arbitrary_extension_excluded


def test_dependency_coefficient_support_and_truth_tampering_fail_closed() -> None:
    report = b257.build_b257_minimal_poloidal_flux_factorization()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b208_proof_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b257.B257MinimalPoloidalFluxFactorizationReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    coefficient_tampered = report.model_dump()
    coefficient_tampered["payload"]["flux"]["coefficients_over_beta"][3][
        "coefficient"
    ]["imaginary"] = {"numerator": 1, "denominator": 1}
    with pytest.raises(ValueError, match="flux coefficients drifted"):
        b257.B257MinimalPoloidalFluxFactorizationReport.model_validate(
            coefficient_tampered,
            strict=True,
        )

    support_tampered = report.model_dump()
    support_tampered["payload"]["quadratic"]["complete_projected_support"] = (
        (-2, 0, -4),
        *report.payload.quadratic.complete_projected_support[1:],
    )
    with pytest.raises(ValueError, match="complete projected support drifted"):
        b257.B257MinimalPoloidalFluxFactorizationReport.model_validate(
            support_tampered,
            strict=True,
        )

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["stationary_root_constructed"] = True
    with pytest.raises(ValueError):
        b257.B257MinimalPoloidalFluxFactorizationReport.model_validate(
            truth_tampered,
            strict=True,
        )


def test_certificate_uses_only_exact_rational_convolution() -> None:
    source = Path(b257.__file__).read_text(encoding="utf-8")

    assert "numpy" not in source
    assert "float(" not in source
    assert "complex(" not in source
    assert hashlib.sha256(b257.PLAN_PATH.read_bytes()).hexdigest() == b257.PLAN_SHA256
    assert hashlib.sha256(b257.PROOF_PATH.read_bytes()).hexdigest() == b257.PROOF_SHA256
