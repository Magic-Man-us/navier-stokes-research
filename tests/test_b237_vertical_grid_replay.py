from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b236_odd_horizontal_extension as b236
from ns_persistence.experiments import b237_vertical_grid_replay as b237

ROOT = Path(__file__).resolve().parents[1]
B236_REPORT_PATH = ROOT / "research" / "runs" / "b236-odd-horizontal-extension" / "b236-report.json"
B237_REPORT_PATH = ROOT / "research" / "runs" / "b237-vertical-grid-replay" / "b237-report.json"


def _coefficient_vector(
    coefficients: tuple[b235.FourierCoefficient, ...],
) -> b235.ComplexVector:
    return np.array(
        [complex(coefficient.real, coefficient.imaginary) for coefficient in coefficients],
        dtype=np.complex128,
    )


def _absolute_overlap(
    baseline: tuple[b235.FourierCoefficient, ...],
    replay: tuple[b235.FourierCoefficient, ...],
) -> float:
    baseline_vector = _coefficient_vector(baseline)
    replay_vector = _coefficient_vector(replay)
    return float(
        abs(np.vdot(baseline_vector, replay_vector))
        / (np.linalg.norm(baseline_vector) * np.linalg.norm(replay_vector))
    )


def _candidate_vector(row: b235.CutoffResult) -> b235.ComplexVector:
    cutoff = b234.CutoffSpec(
        maximum_y_frequency=row.maximum_y_frequency,
        maximum_z_frequency=row.maximum_z_frequency,
    )
    modes = b234._mode_census(cutoff)
    values = {
        (coefficient.y_frequency, coefficient.z_frequency): complex(
            coefficient.real,
            coefficient.imaginary,
        )
        for coefficient in row.candidate.low_coefficients + row.candidate.high_coefficients
    }
    return np.array([values[mode] for mode in modes], dtype=np.complex128)


def test_b235_remains_4096_only_while_b237_accepts_only_8192() -> None:
    b235_payload = b235.canonical_configuration().model_dump()
    b235_payload["vertical_grid"] = 8192

    with pytest.raises(ValidationError, match="4096-point vertical grid"):
        b235.B235Configuration.model_validate(b235_payload, strict=True)

    configuration = b237.canonical_configuration()
    assert configuration.baseline_vertical_grid == 4096
    assert configuration.vertical_grid == 8192
    assert b237.canonical_cutoffs() == ((9, 64), (11, 64), (13, 64))


def test_new_frequency_census_is_the_exact_asymmetric_set_difference() -> None:
    configuration = b237.canonical_configuration()
    census, observed = b237._signed_frequency_census(configuration)
    baseline = set(int(value) for value in b235._signed_vertical_frequencies(b235.VERTICAL_GRID))
    replay = set(int(value) for value in b235._signed_vertical_frequencies(b237.VERTICAL_GRID))
    expected = np.array(sorted(replay - baseline), dtype=np.int64)

    assert np.array_equal(np.sort(observed), expected)
    assert census.absent_signed_frequency_count == 4096
    assert (census.most_negative_frequency, census.negative_frequency_closest_to_zero) == (
        -4096,
        -2049,
    )
    assert (census.positive_frequency_closest_to_zero, census.most_positive_frequency) == (
        2048,
        4095,
    )
    assert -2048 not in observed
    assert 2048 in observed


def test_8192_fft_kernel_matches_a_fresh_dense_padded_assembly() -> None:
    configuration = b237.canonical_configuration()
    profile_configuration = b234.deep_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    input_cutoff = b234.CutoffSpec(maximum_y_frequency=1, maximum_z_frequency=2)
    output_cutoff = b234.CutoffSpec(maximum_y_frequency=4, maximum_z_frequency=4)
    input_modes = b234._mode_census(input_cutoff)
    output_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        profile,
        output_cutoff,
    )
    input_values = np.array(
        [complex(index + 1, (-1) ** index / 11.0) for index in range(len(input_modes))],
        dtype=np.complex128,
    )
    padded_values = np.zeros(len(output_assembly.modes), dtype=np.complex128)
    output_index = {mode: index for index, mode in enumerate(output_assembly.modes)}
    for mode, value in zip(input_modes, input_values, strict=True):
        padded_values[output_index[mode]] = value
    expected = output_assembly.matrix @ padded_values
    action = b235.apply_fft_resolved_adjoint(
        configuration,
        profile.coefficients,
        input_modes,
        input_values[:, None],
        output_cutoff.maximum_y_frequency,
    )
    observed = np.array(
        [
            action.coefficients[
                mode[0] + output_cutoff.maximum_y_frequency,
                mode[1] % configuration.vertical_grid,
                0,
            ]
            for mode in output_assembly.modes
        ],
        dtype=np.complex128,
    )

    assert observed == pytest.approx(expected, rel=2e-13, abs=2e-17)


def test_persisted_report_replays_and_reconstructs_grid_comparisons() -> None:
    baseline = b236.B236OddHorizontalExtensionReport.model_validate_json(
        B236_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    persisted = b237.B237VerticalGridReplayReport.model_validate_json(
        B237_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    replayed = b237.run_canonical_b237_vertical_grid_replay(baseline)
    baseline_rows = {
        (row.maximum_y_frequency, row.maximum_z_frequency): row for row in baseline.payload.cutoffs
    }

    assert replayed == persisted
    assert persisted.payload.baseline_payload_sha256 == baseline.payload_sha256
    assert persisted.payload.grid_stability_passed
    for comparison in persisted.payload.cutoffs:
        cutoff = (comparison.maximum_y_frequency, comparison.maximum_z_frequency)
        assert comparison.baseline == baseline_rows[cutoff]
        assert comparison.replay.residual.fft_vertical_grid == 8192
        assert comparison.selected_parity_agrees
        assert comparison.replay.reflection.selected_parity == "odd_y"
        assert comparison.low_vector_absolute_overlap == pytest.approx(
            _absolute_overlap(
                comparison.baseline.candidate.low_coefficients,
                comparison.replay.candidate.low_coefficients,
            ),
            rel=5e-13,
        )
        assert comparison.high_vector_absolute_overlap == pytest.approx(
            _absolute_overlap(
                comparison.baseline.candidate.high_coefficients,
                comparison.replay.candidate.high_coefficients,
            ),
            rel=5e-13,
        )
        assert comparison.total_residual_relative_change < 1e-8
        assert comparison.vertical_residual_relative_change < 1e-8
        assert 1.0 - comparison.low_vector_absolute_overlap < 1e-8
        assert 1.0 - comparison.high_vector_absolute_overlap < 1e-8
        assert comparison.newly_resolved_total_residual_energy_fraction < 1e-8

    truth = persisted.payload.truth
    assert truth.grid_stability_is_sampling_only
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


def test_newly_resolved_band_reconstructs_from_the_persisted_candidate() -> None:
    report = b237.B237VerticalGridReplayReport.model_validate_json(
        B237_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    configuration = report.payload.configuration
    profile = b234._profile_samples(b234.deep_configuration(), configuration.vertical_grid)
    baseline_frequencies = set(
        int(value) for value in b235._signed_vertical_frequencies(b235.VERTICAL_GRID)
    )

    for comparison in report.payload.cutoffs:
        row = comparison.replay
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=row.maximum_y_frequency,
            maximum_z_frequency=row.maximum_z_frequency,
        )
        modes = b234._mode_census(cutoff)
        candidate = _candidate_vector(row)
        action = b235.apply_fft_resolved_adjoint(
            configuration,
            profile.coefficients,
            modes,
            candidate[:, None],
            row.maximum_y_frequency + configuration.horizontal_padding,
        )
        absent_mask = np.array(
            [int(value) not in baseline_frequencies for value in action.vertical_frequencies],
            dtype=np.bool_,
        )
        normalized = float(
            np.linalg.norm(action.coefficients[:, absent_mask, 0]) / row.candidate.total_norm
        )
        fraction = (normalized / row.residual.fft_resolved_total_normalized_residual) ** 2

        assert comparison.newly_resolved_normalized_residual == pytest.approx(
            normalized,
            rel=5e-13,
            abs=1e-30,
        )
        assert comparison.newly_resolved_total_residual_energy_fraction == pytest.approx(
            fraction,
            rel=5e-13,
            abs=1e-30,
        )


def test_report_digest_rejects_tampering() -> None:
    report = b237.B237VerticalGridReplayReport.model_validate_json(
        B237_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b237.B237VerticalGridReplayReport.model_validate_json(tampered)
