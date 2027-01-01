from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b230_point_layer_source_span as b230

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE = ROOT / "research/runs/b230-point-layer-source-span/b230-certificate.json"


def test_builds_exact_point_layer_source_span_certificate() -> None:
    certificate = b230.build_b230_point_layer_source_span_certificate()

    assert certificate.verdict == "CANONICAL_POINT_LAYER_LOCAL_SOURCE_SPAN_INCOMPATIBLE"


def test_adjacent_flow_matrix_exactly_annihilates_eta_three_and_eta_six() -> None:
    w = Fraction(3, 7)
    q = Fraction(-5, 11)
    w_prime = Fraction(13, 17)
    q_prime = Fraction(-19, 23)
    matrix = b230.adjacent_flow_matrix(w, q, w_prime, q_prime)
    derivative_matrix = ((w, q), (q, w))
    coefficient_matrix = (
        (4 * w_prime, Fraction(5, 2) * q_prime),
        (-2 * q_prime, -5 * w_prime),
    )

    for row in range(2):
        for column in range(2):
            residual = (
                derivative_matrix[row][0] * matrix[0][column]
                + derivative_matrix[row][1] * matrix[1][column]
                + coefficient_matrix[row][column]
            )
            assert residual == 0


def test_simple_zero_flow_matrix_matches_the_exact_b228_trace() -> None:
    p = Fraction(-7, 3)
    q = Fraction(11, 5)
    q_prime = Fraction(-13, 17)

    assert b230.adjacent_flow_matrix(Fraction(0), q, p, q_prime) == (
        (2 * q_prime / q, 5 * p / q),
        (-4 * p / q, -Fraction(5, 2) * q_prime / q),
    )


def test_parameter_ledger_and_physical_determinant_scalings_are_exact() -> None:
    certificate = b230.build_b230_point_layer_source_span_certificate()
    parameters = certificate.mathematics.parameters

    assert parameters.delta.as_fraction() == Fraction(1, 100)
    assert parameters.planar_amplitude.as_fraction() == Fraction(1, 10_000)
    assert parameters.low_response_amplitude.as_fraction() == Fraction(1, 1_000_000)
    assert parameters.beta.as_fraction() == Fraction(1, 100_000_000)
    assert parameters.amplitude_ratio.as_fraction() == Fraction(1, 100)
    assert parameters.beta_to_planar_ratio.as_fraction() == Fraction(1, 10_000)
    assert parameters.spectral_value.as_fraction() == Fraction(5, 2)
    assert parameters.elliptic_shift.as_fraction() == Fraction(45, 2)
    assert all(
        row.physical_trace_determinant_scaling == "B^2_times_normalized_trace_determinant"
        for row in certificate.mathematics.phases
    )
    assert all(
        row.physical_source_span_determinant_scaling
        == "h*B^3_times_normalized_source_span_determinant_for_h_equals_one"
        for row in certificate.mathematics.phases
    )


def test_both_phase_source_span_determinants_are_interval_certified() -> None:
    plus, minus = b230.build_b230_point_layer_source_span_certificate().mathematics.phases

    assert plus.normalized_derivative_matrix_determinant_on_root_bracket.upper.as_fraction() < 0
    assert minus.normalized_derivative_matrix_determinant_on_root_bracket.upper.as_fraction() < 0
    assert plus.normalized_trace_determinant.upper.as_fraction() < -5 * 10**15
    assert minus.normalized_trace_determinant.lower.as_fraction() > 3 * 10**16
    assert plus.normalized_source_span_determinant_for_h_equals_one.upper.as_fraction() < -(10**26)
    assert (
        minus.normalized_source_span_determinant_for_h_equals_one.upper.as_fraction() < -2 * 10**27
    )


def test_digest_replays_and_rejects_tampering() -> None:
    certificate = b230.build_b230_point_layer_source_span_certificate()

    assert (
        b230.B230PointLayerSourceSpanCertificate.model_validate_json(certificate.model_dump_json())
        == certificate
    )
    tampered = certificate.model_dump_json().replace(
        certificate.mathematical_sha256,
        "0" * 64,
    )
    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b230.B230PointLayerSourceSpanCertificate.model_validate_json(tampered)


def test_persisted_certificate_is_deterministic_and_scope_is_narrow() -> None:
    built = b230.build_b230_point_layer_source_span_certificate()
    persisted = b230.B230PointLayerSourceSpanCertificate.model_validate_json(
        CERTIFICATE.read_text(encoding="utf-8"),
        strict=True,
    )
    truth = built.mathematics.truth

    assert built == persisted
    assert truth.open_parameter_neighborhood_persistence_proved
    assert not truth.uniform_delta_or_amplitude_split_result_proved
    assert truth.finite_width_profilewise_persistence_proved
    assert not truth.finite_width_uniform_numeric_threshold_proved
    assert not truth.global_periodic_or_monodromy_result_proved
    assert not truth.remaining_shells_closed
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.regularity_theorem_proved
    assert not truth.clay_problem_solved


def test_singular_adjacent_derivative_matrix_is_rejected() -> None:
    with pytest.raises(ValueError, match="derivative matrix is singular"):
        b230.adjacent_flow_matrix(Fraction(1), Fraction(1), Fraction(2), Fraction(3))
