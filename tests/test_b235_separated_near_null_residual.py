from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research" / "runs" / "b235-separated-near-null-residual" / "b235-report.json"


def _basis_matrix(basis: b235.ReflectionBasis) -> b235.ComplexMatrix:
    matrix = np.zeros((basis.full_dimension, len(basis.labels)), dtype=np.complex128)
    columns = np.arange(len(basis.labels))
    matrix[basis.primary_indices, columns] += basis.primary_weights
    matrix[basis.reflected_indices, columns] += basis.reflected_weights
    return matrix


def _profile() -> b234._ProfileSamples:
    return b234._profile_samples(b234.deep_configuration(), b235.VERTICAL_GRID)


def test_canonical_sweeps_are_separated_and_deduplicated() -> None:
    configuration = b235.canonical_configuration()

    assert configuration.fixed_nz_sweep.axis == "fixed_nz"
    assert configuration.fixed_ny_sweep.axis == "fixed_ny"
    assert b235.canonical_cutoffs() == (
        (5, 64),
        (6, 64),
        (7, 64),
        (8, 64),
        (9, 64),
        (9, 32),
        (9, 40),
        (9, 48),
        (9, 56),
    )
    assert len(set(b235.canonical_cutoffs())) == 9


def test_principal_slice_matches_a_fresh_small_assembly() -> None:
    configuration = b234.deep_configuration()
    profile = _profile()
    maximum_cutoff = b234.CutoffSpec(maximum_y_frequency=3, maximum_z_frequency=4)
    small_cutoff = b234.CutoffSpec(maximum_y_frequency=2, maximum_z_frequency=3)
    maximum = b234._assemble_adjoint_matrix(configuration, profile, maximum_cutoff)
    sliced = b235.slice_principal_compression(
        maximum.modes,
        maximum.matrix,
        small_cutoff,
    )
    fresh = b234._assemble_adjoint_matrix(configuration, profile, small_cutoff)

    assert sliced.modes == fresh.modes
    assert sliced.matrix == pytest.approx(fresh.matrix, rel=0.0, abs=0.0)


def test_reflection_bases_are_orthonormal_complete_and_block_diagonal() -> None:
    configuration = b234.deep_configuration()
    profile = _profile()
    cutoff = b234.CutoffSpec(maximum_y_frequency=2, maximum_z_frequency=3)
    assembly = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    even = b235.reflection_basis(assembly.modes, "even_y")
    odd = b235.reflection_basis(assembly.modes, "odd_y")
    even_matrix = _basis_matrix(even)
    odd_matrix = _basis_matrix(odd)
    combined = np.concatenate((even_matrix, odd_matrix), axis=1)

    assert len(even.labels) == 20
    assert len(odd.labels) == 14
    assert combined.shape == (34, 34)
    assert combined.conjugate().T @ combined == pytest.approx(
        np.eye(34),
        rel=0.0,
        abs=3e-16,
    )
    assert b235.compress_reflection_block(
        assembly.matrix,
        even,
        odd,
    ) == pytest.approx(np.zeros((20, 14)), rel=0.0, abs=2e-20)
    recombined = combined.conjugate().T @ assembly.matrix @ combined
    direct = np.zeros_like(recombined)
    direct[:20, :20] = b235.compress_reflection_block(assembly.matrix, even)
    direct[20:, 20:] = b235.compress_reflection_block(assembly.matrix, odd)
    assert recombined == pytest.approx(direct, rel=0.0, abs=2e-20)


def test_reflection_block_minimum_equals_full_feshbach_minimum() -> None:
    configuration = b234.deep_configuration()
    profile = _profile()
    cutoff = b234.CutoffSpec(maximum_y_frequency=2, maximum_z_frequency=3)
    assembly = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    even = b235._parity_computation(assembly.modes, assembly.matrix, "even_y")
    odd = b235._parity_computation(assembly.modes, assembly.matrix, "odd_y")
    mode_index = {mode: index for index, mode in enumerate(assembly.modes)}
    low_indices = [mode_index[mode] for mode in b233.LOW_MODES]
    low_set = set(low_indices)
    high_indices = [index for index in range(len(assembly.modes)) if index not in low_set]
    low_low = assembly.matrix[np.ix_(low_indices, low_indices)]
    low_high = assembly.matrix[np.ix_(low_indices, high_indices)]
    high_low = assembly.matrix[np.ix_(high_indices, low_indices)]
    high_high = assembly.matrix[np.ix_(high_indices, high_indices)]
    full_feshbach = low_low - low_high @ np.linalg.solve(high_high, high_low)
    full_minimum = np.linalg.svd(full_feshbach, compute_uv=False)[-1]

    assert full_minimum == pytest.approx(
        min(even.singular_values[-1], odd.singular_values[-1]),
        rel=2e-13,
    )


def test_candidate_phase_is_invariant_under_a_common_phase() -> None:
    modes = b234._mode_census(b234.CutoffSpec(maximum_y_frequency=2, maximum_z_frequency=3))
    mode_index = {mode: index for index, mode in enumerate(modes)}
    low = np.zeros(len(modes), dtype=np.complex128)
    high = np.zeros(len(modes), dtype=np.complex128)
    for position, mode in enumerate(b233.LOW_MODES, start=1):
        low[mode_index[mode]] = complex(position, -position / 3.0)
    high[mode_index[(2, 3)]] = complex(-2.0, 5.0)
    phase = np.exp(1j * 0.731)
    canonical = b235.canonicalize_candidate_phase(modes, low, high)
    rotated = b235.canonicalize_candidate_phase(modes, phase * low, phase * high)

    assert rotated[0] == pytest.approx(canonical[0], rel=0.0, abs=2e-15)
    assert rotated[1] == pytest.approx(canonical[1], rel=0.0, abs=2e-15)
    assert rotated[2] == canonical[2]
    assert rotated[3] < 2e-15


def test_fft_resolved_action_matches_a_fresh_dense_padded_assembly() -> None:
    configuration = b235.canonical_configuration()
    profile_configuration = b234.deep_configuration()
    profile = _profile()
    input_cutoff = b234.CutoffSpec(maximum_y_frequency=1, maximum_z_frequency=2)
    output_cutoff = b234.CutoffSpec(maximum_y_frequency=4, maximum_z_frequency=4)
    input_modes = b234._mode_census(input_cutoff)
    output_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        profile,
        output_cutoff,
    )
    input_values = np.array(
        [complex(index + 1, (-1) ** index / 7.0) for index in range(len(input_modes))],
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


def test_minus_response_sign_cancels_the_finite_high_equations() -> None:
    configuration = b234.deep_configuration()
    profile = _profile()
    cutoff = b234.CutoffSpec(maximum_y_frequency=2, maximum_z_frequency=3)
    assembly = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    computation = b235._parity_computation(assembly.modes, assembly.matrix, "even_y")
    candidate = computation.full_low_vector + computation.full_high_vector
    wrong_sign_candidate = computation.full_low_vector - computation.full_high_vector
    mode_index = {mode: index for index, mode in enumerate(assembly.modes)}
    low_indices = [mode_index[mode] for mode in b233.LOW_MODES]
    low_set = set(low_indices)
    high_indices = [index for index in range(len(assembly.modes)) if index not in low_set]
    residual = assembly.matrix @ candidate
    wrong_sign_residual = assembly.matrix @ wrong_sign_candidate
    normalized_interior = np.linalg.norm(residual) / np.linalg.norm(candidate)
    predicted = computation.singular_values[-1] / np.linalg.norm(candidate)

    assert np.linalg.norm(residual[high_indices]) < 2e-17
    assert np.linalg.norm(wrong_sign_residual[high_indices]) > 1e-5
    assert normalized_interior == pytest.approx(predicted, rel=2e-12)


def test_persisted_report_replays_and_every_proof_flag_stays_false() -> None:
    persisted = b235.B235SeparatedNearNullResidualReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    replayed = b235.run_canonical_b235_separated_near_null_residual()
    truth = persisted.payload.truth

    assert replayed == persisted
    assert persisted.verdict == "RECONNAISSANCE_ONLY"
    rows = {
        (row.maximum_y_frequency, row.maximum_z_frequency): row for row in persisted.payload.cutoffs
    }
    assert tuple(
        rows[(maximum_y, 64)].reflection.selected_parity for maximum_y in range(5, 10)
    ) == (
        "odd_y",
        "even_y",
        "odd_y",
        "even_y",
        "odd_y",
    )
    assert all(
        row.residual.fft_resolved_exterior_normalized_residual
        > 1_000.0 * row.residual.finite_interior_normalized_residual
        for row in rows.values()
    )
    assert all(row.residual.defect_proxy_to_singular_value_ratio > 1.0e8 for row in rows.values())
    odd_horizontal_residuals = tuple(
        rows[(maximum_y, 64)].residual.fft_resolved_total_normalized_residual
        for maximum_y in (5, 7, 9)
    )
    assert odd_horizontal_residuals[0] > odd_horizontal_residuals[1]
    assert odd_horizontal_residuals[1] > odd_horizontal_residuals[2]
    vertical_residuals = tuple(
        rows[(9, maximum_z)].residual.fft_resolved_total_normalized_residual
        for maximum_z in (32, 40, 48, 56, 64)
    )
    assert max(vertical_residuals) / min(vertical_residuals) < 1.1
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


def test_report_digest_rejects_tampering() -> None:
    report = b235.B235SeparatedNearNullResidualReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b235.B235SeparatedNearNullResidualReport.model_validate_json(tampered)


def test_cutoff_schema_rejects_an_incomplete_high_vector() -> None:
    report = b235.B235SeparatedNearNullResidualReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    row = report.payload.cutoffs[0]
    payload = row.model_dump()
    payload["candidate"]["high_coefficients"] = payload["candidate"]["high_coefficients"][:-1]

    with pytest.raises(ValidationError, match=r"high coefficient (norm|census)"):
        b235.CutoffResult.model_validate(payload, strict=True)
