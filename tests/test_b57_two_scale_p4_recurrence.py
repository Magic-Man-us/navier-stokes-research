from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import b57_two_scale_p4_generator as generator
import pytest
import test_finite_support_clean_edge_obstruction as exact
from pydantic import ValidationError

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b57-two-scale-p4-tail.md"
METRICS_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "runs"
    / "b57-two-scale-p4"
    / "b57-two-scale-p4-metrics.json"
)


def test_canonical_p4_certificate_is_present_and_self_consistent() -> None:
    certificate_bytes = generator.CERTIFICATE_PATH.read_bytes()
    certificate = generator.TwoScaleP4Certificate.model_validate_json(certificate_bytes)

    assert hashlib.sha256(certificate_bytes).hexdigest() == generator.EXPECTED_CERTIFICATE_DIGEST
    assert certificate.support_counts == generator.EXPECTED_SUPPORT_COUNTS
    assert certificate.field_digests == generator.EXPECTED_FIELD_DIGESTS
    assert generator._wiener_digest(certificate.wiener) == generator.EXPECTED_WIENER_DIGEST
    assert certificate.worker_count == 32


def test_low_order_recurrence_reconstructs_the_sealed_prefix() -> None:
    coefficients = generator._low_order_coefficients()
    certificate = generator.TwoScaleP4Certificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_bytes()
    )

    assert tuple(len(field) for field in coefficients) == certificate.support_counts[:3]
    assert (
        tuple(generator._field_digest(field) for field in coefficients)
        == (certificate.field_digests[:3])
    )


def test_child_initialized_parallel_convolution_matches_the_exact_serial_map() -> None:
    initial = generator._initial()
    direction = generator._low_order_coefficients()[1]

    assert generator._parallel_linearized(initial, direction) == exact._linearized_nonlinear(
        initial, direction
    )
    assert generator._parallel_linearized({}, initial) == {}


def test_p4_gate_records_its_exact_scope() -> None:
    certificate = generator.TwoScaleP4Certificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_bytes()
    )

    assert certificate.lattice_constant == 1_647_721
    assert certificate.nonlinear_constant == generator.NONLINEAR_CONSTANT
    assert certificate.bootstrap_threshold == generator.BOOTSTRAP_THRESHOLD
    assert certificate.denominator_closes
    assert certificate.bootstrap_closes
    assert certificate.normalized_tail is not None
    assert certificate.normalized_tail < certificate.bootstrap_threshold
    assert certificate.nonclaims == generator.NONCLAIMS


def test_synchronized_wiener_tail_forgery_is_rejected() -> None:
    certificate = generator.TwoScaleP4Certificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_bytes()
    )
    forgery = certificate.model_dump()
    forged_wiener = tuple(
        tuple(
            value + Fraction(1, 10**40) if (row, column) == (4, 4) else value
            for column, value in enumerate(values)
        )
        for row, values in enumerate(certificate.wiener)
    )
    forgery["wiener"] = forged_wiener
    forgery["residual_moments"] = generator._residual_moments(forged_wiener)
    forgery["forcing"] = generator._forcing(forgery["residual_moments"])

    with pytest.raises(ValidationError, match="exact p4 Wiener table"):
        generator.TwoScaleP4Certificate.model_validate(forgery)


def test_synchronized_mixing_cap_forgery_and_failed_closure_are_rejected() -> None:
    certificate = generator.TwoScaleP4Certificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_bytes()
    )
    forgery = certificate.model_dump()
    forged_cap = Fraction(1)
    forged_denominator = 1 - (forged_cap + Fraction(1, 4)) * certificate.horizon
    forgery["mixing_cap"] = forged_cap
    forgery["stability_denominator"] = forged_denominator
    forgery["normalized_tail"] = certificate.forcing / forged_denominator

    with pytest.raises(ValidationError, match="p4 tail gate is inconsistent"):
        generator.TwoScaleP4Certificate.model_validate(forgery)

    failed_closure = certificate.model_dump()
    failed_closure["normalized_tail"] = None
    failed_closure["denominator_closes"] = False
    failed_closure["bootstrap_closes"] = False
    with pytest.raises(ValidationError, match="p4 tail gate is inconsistent"):
        generator.TwoScaleP4Certificate.model_validate(failed_closure)


def test_telemetry_is_separate_and_records_safe_p4_headroom() -> None:
    metrics = generator.RunMetrics.model_validate_json(METRICS_PATH.read_bytes())

    assert metrics.worker_count == 32
    assert metrics.memory_sample_count == 797
    assert 2 * metrics.peak_tree_pss_bytes < metrics.launch_memory_available_bytes


def test_proof_records_the_tail_theorem_and_its_open_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "state-tail theorem, not yet a two-passage theorem",
        "C_lat(4394)=1,647,721",
        "Y_4",
        "1/16,477,210",
        "peak aggregate PSS",
        "order five is not the next move",
        "no fast passage",
        "no global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
