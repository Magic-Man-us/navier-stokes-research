from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
from pydantic import ValidationError

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "b57-two-scale-p4-window-obstruction.md"
)
METRICS_PATH = (
    Path(__file__).resolve().parents[1]
    / "research"
    / "runs"
    / "b57-two-scale-p4-diagnostics"
    / "b57-two-scale-p4-diagnostics-metrics.json"
)


def test_canonical_two_cutoff_diagnostics_reconstruct_every_interval() -> None:
    certificate_bytes = diagnostics.CERTIFICATE_PATH.read_bytes()
    certificate = diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(certificate_bytes)

    assert hashlib.sha256(certificate_bytes).hexdigest() == diagnostics.EXPECTED_CERTIFICATE_DIGEST
    assert certificate.source_tail_digest == diagnostics.SOURCE_TAIL_DIGEST
    assert tuple(chart.name for chart in certificate.charts) == ("high", "low")


def test_diagnostic_outcome_and_scope_are_frozen() -> None:
    certificate = diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(
        diagnostics.CERTIFICATE_PATH.read_bytes()
    )

    assert certificate.passage_closes is diagnostics.EXPECTED_PASSAGE_CLOSES
    assert not certificate.passage_closes
    assert diagnostics._positive_windows(certificate.charts)
    assert certificate.nonclaims == diagnostics.NONCLAIMS


def test_both_entire_windows_retain_strict_positive_orientation() -> None:
    certificate = diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(
        diagnostics.CERTIFICATE_PATH.read_bytes()
    )

    for chart in certificate.charts:
        bridge = chart.slabs[2]
        assert bridge.primitives[1][0] > 0
        assert bridge.primitives[2][0] > 0
        assert bridge.primitives[3][0] > 0
        assert bridge.signal[0] > 0
        assert bridge.gamma[0] > 0
        assert bridge.p2[0] > 0
        assert chart.slabs[1].gamma[0] > 0


def test_synchronized_primitive_forgery_is_rejected() -> None:
    certificate = diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(
        diagnostics.CERTIFICATE_PATH.read_bytes()
    )
    forgery = certificate.model_dump()
    chart = certificate.charts[0]
    primitive_rows = tuple(
        tuple(
            value + Fraction(1) if (row, column) == (0, 0) else value
            for column, value in enumerate(series)
        )
        for row, series in enumerate(chart.normalized_primitives)
    )
    primitives = (
        primitive_rows[0],
        primitive_rows[1],
        primitive_rows[2],
        primitive_rows[3],
        primitive_rows[4],
    )
    forged_chart = chart.model_dump()
    forged_chart["normalized_primitives"] = primitives
    forged_chart["primitive_digest"] = diagnostics._primitive_digest(primitives)
    forgery["charts"] = (forged_chart, certificate.charts[1].model_dump())

    with pytest.raises(ValidationError, match="exact primitive-series digests"):
        diagnostics.TwoScaleDiagnosticsCertificate.model_validate(forgery)


def test_diagnostic_telemetry_is_noncanonical_and_within_recorded_headroom() -> None:
    metrics = tail_generator.RunMetrics.model_validate_json(METRICS_PATH.read_bytes())

    assert metrics.worker_count == 32
    assert metrics.memory_sample_count == 836
    assert 2 * metrics.peak_tree_pss_bytes < metrics.launch_memory_available_bytes


def test_proof_records_positive_windows_and_exact_schedule_obstruction() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "two disjoint positive-orientation windows",
        "`Gamma>1` throughout both windows",
        "inherited B55 passage schedule fails",
        "H_gamma >3.9151351564e59",
        "H_gamma >3.0402085854e60",
        "not a claim that the actual trajectory can never cross later",
        "no open-ball neighborhood",
        "global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
