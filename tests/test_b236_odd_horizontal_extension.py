from __future__ import annotations

from itertools import pairwise
from math import isclose, sqrt
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b236_odd_horizontal_extension as b236

ROOT = Path(__file__).resolve().parents[1]
B235_REPORT_PATH = (
    ROOT / "research" / "runs" / "b235-separated-near-null-residual" / "b235-report.json"
)
B236_REPORT_PATH = ROOT / "research" / "runs" / "b236-odd-horizontal-extension" / "b236-report.json"


def _low_vector(row: b235.CutoffResult) -> b235.ComplexVector:
    return np.array(
        [
            complex(coefficient.real, coefficient.imaginary)
            for coefficient in row.candidate.low_coefficients
        ],
        dtype=np.complex128,
    )


def _absolute_overlap(left: b235.CutoffResult, right: b235.CutoffResult) -> float:
    left_vector = _low_vector(left)
    right_vector = _low_vector(right)
    return float(
        abs(np.vdot(left_vector, right_vector))
        / (np.linalg.norm(left_vector) * np.linalg.norm(right_vector))
    )


def test_canonical_contract_is_the_odd_fixed_nz_extension() -> None:
    configuration = b236.canonical_configuration()

    assert configuration.vertical_grid == 4096
    assert configuration.fixed_maximum_z_frequency == 64
    assert configuration.y_cutoffs == (9, 11, 13)
    assert b236.canonical_cutoffs() == ((9, 64), (11, 64), (13, 64))


def test_persisted_report_replays_the_sealed_b235_row_and_truth_boundary() -> None:
    b235_report = b235.B235SeparatedNearNullResidualReport.model_validate_json(
        B235_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    b236_report = b236.B236OddHorizontalExtensionReport.model_validate_json(
        B236_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    replayed = b236.run_canonical_b236_odd_horizontal_extension()
    prior_row = next(
        row
        for row in b235_report.payload.cutoffs
        if (row.maximum_y_frequency, row.maximum_z_frequency) == (9, 64)
    )
    truth = b236_report.payload.truth

    assert replayed == b236_report
    assert b236_report.verdict == "RECONNAISSANCE_ONLY"
    assert b236_report.payload.cutoffs[0] == prior_row
    assert all(row.reflection.selected_parity == "odd_y" for row in b236_report.payload.cutoffs)
    assert not truth.outward_interval_arithmetic_used
    assert not truth.infinite_fourier_tail_bound_certified
    assert not truth.full_infinite_residual_certified
    assert not truth.full_feshbach_residual_certified
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


def test_persisted_residuals_and_low_vector_overlaps_reconstruct() -> None:
    report = b236.B236OddHorizontalExtensionReport.model_validate_json(
        B236_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rows = report.payload.cutoffs

    for row in rows:
        reconstructed_total = sqrt(
            row.residual.finite_interior_normalized_residual**2
            + row.residual.fft_resolved_exterior_normalized_residual**2
        )
        assert isclose(
            reconstructed_total,
            row.residual.fft_resolved_total_normalized_residual,
            rel_tol=5e-13,
            abs_tol=1e-15,
        )
        assert row.candidate.low_norm_squared == pytest.approx(1.0, rel=5e-13)
        assert row.residual.nyquist_edge_exterior_energy_fraction < 1e-20

    overlaps = tuple(_absolute_overlap(left, right) for left, right in pairwise(rows))
    totals = tuple(row.residual.fft_resolved_total_normalized_residual for row in rows)

    assert all(0.0 <= overlap <= 1.0 + 2e-15 for overlap in overlaps)
    assert totals == pytest.approx(
        (
            2.129113388781343e-4,
            1.796248669328382e-4,
            1.559121877336289e-4,
        ),
        rel=2e-12,
        abs=0.0,
    )
    assert overlaps == pytest.approx(
        (0.9999195860118528, 0.9999973531587382),
        rel=2e-12,
        abs=2e-15,
    )
    assert totals[1] / totals[0] < 0.85
    assert totals[2] / totals[1] < 0.87


def test_report_digest_rejects_tampering() -> None:
    report = b236.B236OddHorizontalExtensionReport.model_validate_json(
        B236_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b236.B236OddHorizontalExtensionReport.model_validate_json(tampered)
