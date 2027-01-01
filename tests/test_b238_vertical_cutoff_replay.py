from __future__ import annotations

import hashlib
from itertools import pairwise
from math import isclose
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b237_vertical_grid_replay as b237
from ns_persistence.experiments import b238_vertical_cutoff_replay as b238

ROOT = Path(__file__).resolve().parents[1]
B237_REPORT_PATH = ROOT / "research" / "runs" / "b237-vertical-grid-replay" / "b237-report.json"
B238_REPORT_PATH = ROOT / "research" / "runs" / "b238-vertical-cutoff-replay" / "b238-report.json"


def _coefficient_map(row: b235.CutoffResult) -> dict[b235.PlanarMode, complex]:
    return {
        (coefficient.y_frequency, coefficient.z_frequency): complex(
            coefficient.real,
            coefficient.imaginary,
        )
        for coefficient in row.candidate.low_coefficients + row.candidate.high_coefficients
    }


def _values(
    coefficients: dict[b235.PlanarMode, complex],
    modes: tuple[b235.PlanarMode, ...],
) -> b235.ComplexVector:
    return np.array([coefficients[mode] for mode in modes], dtype=np.complex128)


def _absolute_overlap(left: b235.ComplexVector, right: b235.ComplexVector) -> float:
    return float(abs(np.vdot(left, right)) / (np.linalg.norm(left) * np.linalg.norm(right)))


def test_canonical_configuration_freezes_ladder_and_thresholds() -> None:
    configuration = b238.canonical_configuration()

    assert configuration.vertical_grid == 8192
    assert configuration.fixed_maximum_y_frequency == 13
    assert configuration.z_cutoffs == (64, 80, 96, 112, 128)
    assert b238.canonical_cutoffs() == (
        (13, 64),
        (13, 80),
        (13, 96),
        (13, 112),
        (13, 128),
    )
    assert configuration.thresholds.final_vertical_residual_ratio == 0.75
    assert configuration.thresholds.final_total_residual_ratio == 1.0

    payload = configuration.model_dump()
    payload["thresholds"]["final_vertical_residual_ratio"] = 0.8
    with pytest.raises(ValidationError, match="frozen pre-run coherence thresholds"):
        b238.B238Configuration.model_validate(payload, strict=True)


def test_maximum_compression_reuses_the_exact_matrix_object() -> None:
    matrix = np.eye(2, dtype=np.complex128)
    assembly = b234._MatrixAssembly(
        modes=((0, 0), (1, 0)),
        matrix=matrix,
        transport_skew_adjoint_defect=0.0,
    )
    maximum = b234.CutoffSpec(
        maximum_y_frequency=b238.FIXED_MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=b238.MAXIMUM_Z_FREQUENCY,
    )

    compression = b238._maximum_or_principal_compression(assembly, maximum)

    assert compression.matrix is matrix


def test_phase_invariant_overlap_and_retained_defect_are_exact() -> None:
    left = np.array([1.0 + 2.0j, -3.0 + 0.5j, 0.25 - 0.75j], dtype=np.complex128)
    phase = np.exp(0.731j)
    rotated = phase * left

    assert b238._absolute_overlap(left, rotated) == pytest.approx(1.0, abs=2e-16)
    assert b238._optimal_phase_retained_relative_defect(left, rotated) < 3e-16


def test_persisted_report_replays_sealed_baseline_and_pass_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    baseline = b237.B237VerticalGridReplayReport.model_validate_json(
        B237_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    persisted = b238.B238VerticalCutoffReplayReport.model_validate_json(
        B238_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    assembly_calls = 0
    slice_calls = 0
    compression_calls = 0
    direct_maximum_calls = 0
    original_assemble = b234._assemble_adjoint_matrix
    original_slice = b235.slice_principal_compression
    original_compression = b238._maximum_or_principal_compression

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
        if cutoff.maximum_z_frequency == b238.MAXIMUM_Z_FREQUENCY:
            direct_maximum_calls += 1
            assert compression.matrix is maximum_assembly.matrix
        return compression

    monkeypatch.setattr(b234, "_assemble_adjoint_matrix", counted_assemble)
    monkeypatch.setattr(b235, "slice_principal_compression", counted_slice)
    monkeypatch.setattr(b238, "_maximum_or_principal_compression", counted_compression)
    replayed = b238.run_canonical_b238_vertical_cutoff_replay(baseline)
    baseline_row = next(
        comparison.replay
        for comparison in baseline.payload.cutoffs
        if (comparison.maximum_y_frequency, comparison.maximum_z_frequency) == (13, 64)
    )

    assert replayed == persisted
    assert assembly_calls == 1
    assert slice_calls == 4
    assert compression_calls == 5
    assert direct_maximum_calls == 1
    assert persisted.payload.baseline_payload_sha256 == baseline.payload_sha256
    assert persisted.payload.cutoffs[0] == baseline_row
    assert persisted.payload.exact_b237_baseline_reproduced
    assert persisted.payload.vertical_cutoff_coherence_passed
    assert tuple(row.matrix_dimension for row in persisted.payload.cutoffs) == (
        3482,
        4346,
        5210,
        6074,
        6938,
    )
    assert all(row.reflection.selected_parity == "odd_y" for row in persisted.payload.cutoffs)
    assert persisted.payload.final_vertical_residual_to_baseline_ratio < 0.75
    assert persisted.payload.final_total_residual_to_baseline_ratio < 1.0

    truth = persisted.payload.truth
    assert truth.finite_vertical_cutoff_coherence_only
    assert not truth.outward_interval_arithmetic_used
    assert not truth.infinite_fourier_tail_bound_certified
    assert not truth.full_infinite_residual_certified
    assert not truth.normalized_infinite_sequence_constructed
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved


def test_persisted_mode_keyed_comparisons_reconstruct_independently() -> None:
    report = b238.B238VerticalCutoffReplayReport.model_validate_json(
        B238_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    for (left, right), comparison in zip(
        pairwise(report.payload.cutoffs),
        report.payload.comparisons,
        strict=True,
    ):
        left_values = _coefficient_map(left)
        right_values = _coefficient_map(right)
        retained_modes = tuple(sorted(left_values))
        admitted_modes = tuple(sorted(set(right_values) - set(left_values)))
        retained_left = _values(left_values, retained_modes)
        retained_right = _values(right_values, retained_modes)
        admitted_right = _values(right_values, admitted_modes)
        full_right = _values(right_values, tuple(sorted(right_values)))
        admitted_fraction = float(
            np.linalg.norm(admitted_right) ** 2 / np.linalg.norm(full_right) ** 2
        )

        assert comparison.nested_full_candidate_absolute_overlap == pytest.approx(
            _absolute_overlap(retained_left, retained_right),
            rel=5e-13,
            abs=2e-15,
        )
        assert comparison.admitted_shell_energy_fraction == pytest.approx(
            admitted_fraction,
            rel=5e-13,
            abs=1e-18,
        )
        assert comparison.optimal_phase_retained_relative_defect == pytest.approx(
            b238._optimal_phase_retained_relative_defect(
                retained_left,
                retained_right,
            ),
            rel=5e-13,
            abs=1e-18,
        )
        assert comparison.selected_parity_agrees
        assert 1.0 - comparison.low_vector_absolute_overlap < 1e-2
        assert 1.0 - comparison.common_high_vector_absolute_overlap < 5e-2
        assert 1.0 - comparison.nested_full_candidate_absolute_overlap < 1e-2
        assert comparison.admitted_shell_energy_fraction < 1e-3

    baseline_vertical = report.payload.cutoffs[0].residual.vertical_exterior_normalized_residual
    final_vertical = report.payload.cutoffs[-1].residual.vertical_exterior_normalized_residual
    assert isclose(
        report.payload.final_vertical_residual_to_baseline_ratio,
        final_vertical / baseline_vertical,
        rel_tol=5e-15,
    )


def test_report_rejects_baseline_and_payload_digest_tampering() -> None:
    report = b238.B238VerticalCutoffReplayReport.model_validate_json(
        B238_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    baseline_tampered = report.model_dump()
    baseline_tampered["payload"]["baseline_payload_sha256"] = "0" * 64

    with pytest.raises(ValidationError, match="sealed canonical B237 payload"):
        b238.B238VerticalCutoffReplayReport.model_validate(baseline_tampered, strict=True)

    row_digest_tampered = report.model_dump()
    row_digest_tampered["payload"]["baseline_ny13_nz64_row_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B237 row digest"):
        b238.B238VerticalCutoffReplayReport.model_validate(row_digest_tampered, strict=True)

    changed_residual = report.payload.cutoffs[0].residual.model_copy(
        update={
            "mean_mode_leakage_norm": (
                report.payload.cutoffs[0].residual.mean_mode_leakage_norm + 1e-30
            )
        }
    )
    changed_row = report.payload.cutoffs[0].model_copy(update={"residual": changed_residual})
    changed_row_digest = hashlib.sha256(changed_row.model_dump_json().encode()).hexdigest()
    changed_payload = report.payload.model_copy(
        update={
            "cutoffs": (changed_row, *report.payload.cutoffs[1:]),
            "baseline_ny13_nz64_row_sha256": changed_row_digest,
        }
    )
    changed_report = report.model_copy(
        update={
            "payload": changed_payload,
            "payload_sha256": hashlib.sha256(
                changed_payload.model_dump_json().encode()
            ).hexdigest(),
        }
    )
    with pytest.raises(ValidationError, match="sealed B237 row digest"):
        b238.B238VerticalCutoffReplayReport.model_validate(
            changed_report.model_dump(),
            strict=True,
        )

    digest_tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)
    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b238.B238VerticalCutoffReplayReport.model_validate_json(digest_tampered)
