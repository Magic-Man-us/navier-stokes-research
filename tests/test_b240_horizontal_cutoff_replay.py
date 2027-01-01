from __future__ import annotations

from itertools import pairwise
from math import isclose
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b238_vertical_cutoff_replay as b238
from ns_persistence.experiments import b240_horizontal_cutoff_replay as b240

ROOT = Path(__file__).resolve().parents[1]
B238_REPORT_PATH = ROOT / "research" / "runs" / "b238-vertical-cutoff-replay" / "b238-report.json"
B240_REPORT_PATH = ROOT / "research" / "runs" / "b240-horizontal-cutoff-replay" / "b240-report.json"


def test_canonical_configuration_freezes_ladder_and_predeclared_thresholds() -> None:
    configuration = b240.canonical_configuration()

    assert configuration.vertical_grid == 8192
    assert configuration.fixed_maximum_z_frequency == 128
    assert configuration.y_cutoffs == (13, 15, 17)
    assert b240.canonical_cutoffs() == ((13, 128), (15, 128), (17, 128))
    assert configuration.thresholds.minimum_selected_singular_gap_ratio == 5.0
    assert configuration.thresholds.nyquist_edge_energy_fraction == 1e-20
    assert configuration.thresholds.consecutive_horizontal_residual_ratio == 0.95
    assert configuration.thresholds.consecutive_total_residual_ratio == 0.95
    assert configuration.thresholds.final_horizontal_residual_ratio == 0.85
    assert configuration.thresholds.final_vertical_residual_ratio == 2.0
    assert configuration.thresholds.final_total_residual_ratio == 0.85
    assert configuration.thresholds.final_vertical_to_total_ratio == 0.25

    payload = configuration.model_dump()
    payload["thresholds"]["final_total_residual_ratio"] = 1.0
    with pytest.raises(ValidationError, match="frozen pre-run thresholds"):
        b240.B240Configuration.model_validate(payload, strict=True)


def test_maximum_compression_reuses_the_exact_matrix_object() -> None:
    matrix = np.eye(2, dtype=np.complex128)
    assembly = b234._MatrixAssembly(
        modes=((0, 0), (1, 0)),
        matrix=matrix,
        transport_skew_adjoint_defect=0.0,
    )
    maximum = b234.CutoffSpec(
        maximum_y_frequency=b240.MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=b240.FIXED_MAXIMUM_Z_FREQUENCY,
    )

    compression = b240._maximum_or_principal_compression(assembly, maximum)

    assert compression.matrix is matrix


def test_persisted_report_replays_sealed_b238_baseline_and_passes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = b238.B238VerticalCutoffReplayReport.model_validate_json(
        B238_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    persisted = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        B240_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    assembly_calls = 0
    slice_calls = 0
    compression_calls = 0
    direct_maximum_calls = 0
    original_assemble = b234._assemble_adjoint_matrix
    original_slice = b235.slice_principal_compression
    original_compression = b240._maximum_or_principal_compression

    def counted_assemble(
        configuration: b234.HeatLayerConfiguration,
        profile: b234._ProfileSamples,
        cutoff: b234.CutoffSpec,
    ) -> b234._MatrixAssembly:
        nonlocal assembly_calls
        assembly_calls += 1
        return original_assemble(configuration, profile, cutoff)

    def counted_slice(
        maximum_modes: tuple[b235.PlanarMode, ...],
        maximum_matrix: b235.ComplexMatrix,
        cutoff: b234.CutoffSpec,
    ) -> b235.MatrixCompression:
        nonlocal slice_calls
        slice_calls += 1
        return original_slice(maximum_modes, maximum_matrix, cutoff)

    def counted_compression(
        maximum_assembly: b234._MatrixAssembly,
        cutoff: b234.CutoffSpec,
    ) -> b235.MatrixCompression:
        nonlocal compression_calls, direct_maximum_calls
        compression_calls += 1
        compression = original_compression(maximum_assembly, cutoff)
        if cutoff.maximum_y_frequency == b240.MAXIMUM_Y_FREQUENCY:
            direct_maximum_calls += 1
            assert compression.matrix is maximum_assembly.matrix
        return compression

    monkeypatch.setattr(b234, "_assemble_adjoint_matrix", counted_assemble)
    monkeypatch.setattr(b235, "slice_principal_compression", counted_slice)
    monkeypatch.setattr(b240, "_maximum_or_principal_compression", counted_compression)
    replayed = b240.run_canonical_b240_horizontal_cutoff_replay(baseline)

    assert replayed == persisted
    assert assembly_calls == 1
    assert slice_calls == 2
    assert compression_calls == 3
    assert direct_maximum_calls == 1
    assert persisted.payload.cutoffs[0] == baseline.payload.cutoffs[-1]
    assert persisted.payload.exact_b238_baseline_reproduced
    assert persisted.payload.horizontal_cutoff_coherence_passed
    assert tuple(row.matrix_dimension for row in persisted.payload.cutoffs) == (
        6938,
        7966,
        8994,
    )
    assert all(row.reflection.selected_parity == "odd_y" for row in persisted.payload.cutoffs)
    assert persisted.payload.final_horizontal_residual_to_baseline_ratio < 0.85
    assert persisted.payload.final_vertical_residual_to_baseline_ratio < 2.0
    assert persisted.payload.final_total_residual_to_baseline_ratio < 0.85
    assert persisted.payload.final_vertical_to_total_residual_ratio < 0.25
    assert all(
        row.reflection.selected_second_to_first_gap_ratio > 5.0
        and row.residual.nyquist_edge_exterior_energy_fraction < 1e-20
        for row in persisted.payload.cutoffs
    )
    assert (
        b239.normalized_vertical_tail_upper_for(b240.MAXIMUM_Y_FREQUENCY)
        < persisted.payload.analytic_vertical_tail_upper.as_fraction()
    )

    truth = persisted.payload.truth
    assert truth.finite_horizontal_cutoff_coherence_only
    assert truth.pilot_informed_thresholds_frozen_before_canonical_replay
    assert not truth.b239_tail_theorem_silently_extended_to_larger_ny
    assert truth.b239_rational_tail_formula_recomputed_at_ny17
    assert truth.infinite_fourier_tail_bound_for_every_b240_row_certified
    assert not truth.full_infinite_residual_certified
    assert not truth.normalized_cofinal_sequence_constructed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved


def test_persisted_residuals_and_comparisons_reconstruct_independently() -> None:
    report = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        B240_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rows = report.payload.cutoffs
    horizontal = tuple(row.residual.horizontal_exterior_normalized_residual for row in rows)
    vertical = tuple(row.residual.vertical_exterior_normalized_residual for row in rows)
    totals = tuple(row.residual.fft_resolved_total_normalized_residual for row in rows)

    assert horizontal == pytest.approx(
        (1.5517910772113854e-4, 1.3579053763679923e-4, 1.2053400961342832e-4),
        rel=2e-12,
    )
    assert vertical == pytest.approx(
        (1.3637379759992418e-5, 1.734941812523984e-5, 1.9493246798621715e-5),
        rel=2e-12,
    )
    assert totals == pytest.approx(
        (1.5577719245505388e-4, 1.3689438485881656e-4, 1.2210010015392708e-4),
        rel=2e-12,
    )

    for (left, right), comparison in zip(
        pairwise(rows),
        report.payload.comparisons,
        strict=True,
    ):
        left_low, left_high, left_full = b238._candidate_maps(left)
        right_low, right_high, right_full = b238._candidate_maps(right)
        low_modes = tuple(sorted(left_low))
        high_modes = tuple(sorted(left_high))
        retained_modes = tuple(sorted(left_full))
        admitted_modes = tuple(sorted(set(right_full) - set(left_full)))
        left_low_values = b238._values_on_modes(left_low, low_modes)
        right_low_values = b238._values_on_modes(right_low, low_modes)
        left_high_values = b238._values_on_modes(left_high, high_modes)
        right_high_values = b238._values_on_modes(right_high, high_modes)
        left_retained_values = b238._values_on_modes(left_full, retained_modes)
        right_retained_values = b238._values_on_modes(right_full, retained_modes)
        admitted_values = b238._values_on_modes(right_full, admitted_modes)
        right_values = b238._values_on_modes(right_full, tuple(sorted(right_full)))

        assert comparison.low_vector_absolute_overlap == pytest.approx(
            b238._absolute_overlap(left_low_values, right_low_values),
            rel=5e-13,
            abs=2e-15,
        )
        assert comparison.common_high_vector_absolute_overlap == pytest.approx(
            b238._absolute_overlap(left_high_values, right_high_values),
            rel=5e-13,
            abs=2e-15,
        )
        assert comparison.nested_full_candidate_absolute_overlap == pytest.approx(
            b238._absolute_overlap(left_retained_values, right_retained_values),
            rel=5e-13,
            abs=2e-15,
        )
        assert comparison.admitted_shell_energy_fraction == pytest.approx(
            float(np.linalg.norm(admitted_values) ** 2 / np.linalg.norm(right_values) ** 2),
            rel=5e-13,
            abs=1e-18,
        )
        assert comparison.selected_parity_agrees
        assert comparison.horizontal_residual_ratio < 0.95
        assert comparison.total_residual_ratio < 0.95

    baseline = rows[0].residual
    final = rows[-1].residual
    assert isclose(
        report.payload.final_total_residual_to_baseline_ratio,
        final.fft_resolved_total_normalized_residual
        / baseline.fft_resolved_total_normalized_residual,
        rel_tol=5e-15,
    )


def test_report_rejects_baseline_row_and_tail_cotampering() -> None:
    report = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        B240_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    baseline_tampered = report.model_dump()
    baseline_tampered["payload"]["baseline_payload_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed canonical B238 payload"):
        b240.B240HorizontalCutoffReplayReport.model_validate(baseline_tampered, strict=True)

    row_tampered = report.model_dump()
    row_tampered["payload"]["baseline_ny13_nz128_row_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B238 row"):
        b240.B240HorizontalCutoffReplayReport.model_validate(row_tampered, strict=True)

    tail_tampered = report.model_dump()
    tail_tampered["payload"]["maximum_cutoff_analytic_vertical_tail_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="analytic-tail digest"):
        b240.B240HorizontalCutoffReplayReport.model_validate(tail_tampered, strict=True)


def test_report_digest_rejects_tampering() -> None:
    report = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        B240_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b240.B240HorizontalCutoffReplayReport.model_validate_json(tampered)
