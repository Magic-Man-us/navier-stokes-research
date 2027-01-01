from __future__ import annotations

import hashlib
from itertools import pairwise
from math import isclose
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b240_horizontal_cutoff_replay as b240
from ns_persistence.experiments import b241_vertical_extension_falsifier as b241

ROOT = Path(__file__).resolve().parents[1]
B240_REPORT_PATH = ROOT / "research" / "runs" / "b240-horizontal-cutoff-replay" / "b240-report.json"
B241_REPORT_PATH = (
    ROOT / "research" / "runs" / "b241-vertical-extension-falsifier" / "b241-report.json"
)


def test_canonical_configuration_freezes_equal_step_ladder_and_strict_gate() -> None:
    configuration = b241.canonical_configuration()

    assert configuration.fixed_maximum_y_frequency == 17
    assert configuration.z_cutoffs == (128, 160, 192, 224)
    assert b241.canonical_cutoffs() == ((17, 128), (17, 160), (17, 192), (17, 224))
    assert configuration.thresholds.minimum_selected_singular_gap_ratio == 5.0
    assert configuration.thresholds.minimum_opposite_parity_singular_ratio == 5.0
    assert configuration.thresholds.consecutive_total_residual_ratio == 1.0
    assert configuration.thresholds.final_horizontal_residual_ratio == 1.0
    assert configuration.thresholds.final_vertical_residual_ratio == 0.8
    assert configuration.thresholds.final_total_residual_ratio == 0.98

    payload = configuration.model_dump()
    payload["thresholds"]["consecutive_total_residual_ratio"] = 1.01
    with pytest.raises(ValidationError, match="frozen pilot-informed thresholds"):
        b241.B241Configuration.model_validate(payload, strict=True)


def test_maximum_compression_reuses_the_exact_matrix_object() -> None:
    matrix = np.eye(2, dtype=np.complex128)
    assembly = b234._MatrixAssembly(
        modes=((0, 0), (1, 0)),
        matrix=matrix,
        transport_skew_adjoint_defect=0.0,
    )
    maximum = b234.CutoffSpec(
        maximum_y_frequency=b241.FIXED_MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=b241.MAXIMUM_Z_FREQUENCY,
    )

    compression = b241._maximum_or_principal_compression(assembly, maximum)

    assert compression.matrix is matrix


def test_persisted_report_replays_reliable_branch_and_falsifies_hypothesis(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        B240_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    persisted = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    assembly_calls = 0
    slice_calls = 0
    compression_calls = 0
    direct_maximum_calls = 0
    original_assemble = b234._assemble_adjoint_matrix
    original_slice = b235.slice_principal_compression
    original_compression = b241._maximum_or_principal_compression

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
        if cutoff.maximum_z_frequency == b241.MAXIMUM_Z_FREQUENCY:
            direct_maximum_calls += 1
            assert compression.matrix is maximum_assembly.matrix
        return compression

    monkeypatch.setattr(b234, "_assemble_adjoint_matrix", counted_assemble)
    monkeypatch.setattr(b235, "slice_principal_compression", counted_slice)
    monkeypatch.setattr(b241, "_maximum_or_principal_compression", counted_compression)
    replayed = b241.run_canonical_b241_vertical_extension_falsifier(baseline)

    assert replayed == persisted
    assert assembly_calls == 1
    assert slice_calls == 3
    assert compression_calls == 4
    assert direct_maximum_calls == 1
    assert persisted.payload.cutoffs[0] == baseline.payload.cutoffs[-1]
    assert persisted.payload.exact_b240_baseline_reproduced
    assert persisted.payload.branch_reliability_passed
    assert not persisted.payload.vertical_extension_hypothesis_passed

    truth = persisted.payload.truth
    assert truth.pilot_informed_thresholds_frozen_before_canonical_replay
    assert truth.coherent_odd_branch_reliability_passed
    assert not truth.consecutive_total_decay_observed
    assert not truth.requested_endpoint_total_reduction_observed
    assert truth.vertical_extension_hypothesis_falsified
    assert truth.b239_tail_geometry_recomputed_at_nz224
    assert truth.infinite_fourier_tail_bound_for_every_b241_row_certified
    assert not truth.full_infinite_residual_certified
    assert not truth.normalized_cofinal_sequence_constructed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved


def test_persisted_rows_and_comparisons_reconstruct_schedule_dependent_rebound() -> None:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rows = report.payload.cutoffs
    horizontal = tuple(row.residual.horizontal_exterior_normalized_residual for row in rows)
    vertical = tuple(row.residual.vertical_exterior_normalized_residual for row in rows)
    totals = tuple(row.residual.fft_resolved_total_normalized_residual for row in rows)

    assert horizontal == pytest.approx(
        (1.2053400961342832e-4, 1.1895138847532132e-4, 1.182968604803908e-4, 1.1944052650428255e-4),
        rel=2e-12,
    )
    assert vertical == pytest.approx(
        (1.9493246798621715e-5, 2.094584467904148e-5, 1.5610209921513825e-5, 1.4867070521135093e-5),
        rel=2e-12,
    )
    assert totals == pytest.approx(
        (
            1.2210010015392708e-4,
            1.2078146189837099e-4,
            1.1932236239744453e-4,
            1.2036224270495358e-4,
        ),
        rel=2e-12,
    )
    assert tuple(row.matrix_dimension for row in rows) == (8994, 11234, 13474, 15714)
    assert all(row.reflection.selected_parity == "odd_y" for row in rows)

    for (left, right), comparison in zip(pairwise(rows), report.payload.comparisons, strict=True):
        assert comparison == b241._cutoff_comparison(left, right)
    assert report.payload.comparisons[0].total_residual_ratio < 1.0
    assert report.payload.comparisons[1].total_residual_ratio < 1.0
    assert report.payload.comparisons[2].total_residual_ratio > 1.0
    assert report.payload.final_horizontal_residual_to_baseline_ratio < 1.0
    assert report.payload.final_vertical_residual_to_baseline_ratio < 0.8
    assert report.payload.final_total_residual_to_baseline_ratio > 0.98


def test_nz224_exact_tail_recomputes_geometry_and_closes_only_outside_grid() -> None:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tail = b239.normalized_vertical_tail_upper_for_support(17, 224)

    assert b239.omitted_profile_shift_starts(224) == (3872, 3873)
    assert b241._fraction_digest(tail) == (
        "1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148"
    )
    assert tail < report.payload.analytic_vertical_tail_upper.as_fraction()
    assert isclose(float(tail), 6.942919601689978e-149, rel_tol=5e-15)
    assert report.payload.truth.infinite_fourier_tail_bound_for_every_b241_row_certified
    assert not report.payload.truth.full_infinite_residual_certified


def test_report_rejects_baseline_tail_and_verdict_tampering() -> None:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    baseline_tampered = report.model_dump()
    baseline_tampered["payload"]["baseline_payload_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B240 baseline identities"):
        b241.B241VerticalExtensionFalsifierReport.model_validate(
            baseline_tampered,
            strict=True,
        )

    tail_tampered = report.model_dump()
    tail_tampered["payload"]["maximum_cutoff_analytic_vertical_tail_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="analytic-tail digest"):
        b241.B241VerticalExtensionFalsifierReport.model_validate(tail_tampered, strict=True)

    verdict_tampered = report.model_dump()
    verdict_tampered["payload"]["vertical_extension_hypothesis_passed"] = True
    with pytest.raises(ValidationError, match="finite hypothesis verdict"):
        b241.B241VerticalExtensionFalsifierReport.model_validate(verdict_tampered, strict=True)


def test_report_rejects_row_grid_and_digest_cotampering() -> None:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rows = list(report.payload.cutoffs)
    final = rows[-1]
    tampered_residual = final.residual.model_copy(update={"fft_vertical_grid": 4096})
    rows[-1] = final.model_copy(update={"residual": tampered_residual})
    tampered_payload = report.payload.model_copy(update={"cutoffs": tuple(rows)})
    tampered = report.model_dump()
    tampered["payload"] = tampered_payload.model_dump()
    tampered["payload_sha256"] = hashlib.sha256(
        tampered_payload.model_dump_json().encode()
    ).hexdigest()

    with pytest.raises(ValidationError, match="canonical 8192-point FFT grid"):
        b241.B241VerticalExtensionFalsifierReport.model_validate(tampered, strict=True)


def test_report_digest_rejects_tampering() -> None:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b241.B241VerticalExtensionFalsifierReport.model_validate_json(tampered)
