from __future__ import annotations

from math import exp
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234

ROOT = Path(__file__).resolve().parents[1]
RUN_DIRECTORY = ROOT / "research" / "runs" / "b234-heat-layer-adjoint-scout"
INITIAL_REPORT = RUN_DIRECTORY / "b234-initial-report.json"
EXTENDED_REPORT = RUN_DIRECTORY / "b234-extended-report.json"
DEEP_REPORT = RUN_DIRECTORY / "b234-deep-report.json"


@pytest.fixture(scope="module")
def canonical_report() -> b234.B234HeatLayerAdjointScoutReport:
    return b234.run_canonical_b234_heat_layer_adjoint_scout()


@pytest.fixture(scope="module")
def extended_report() -> b234.B234HeatLayerAdjointScoutReport:
    return b234.run_b234_heat_layer_adjoint_scout(b234.extended_configuration())


@pytest.fixture(scope="module")
def deep_report() -> b234.B234HeatLayerAdjointScoutReport:
    return b234.run_b234_heat_layer_adjoint_scout(b234.deep_configuration())


def _load_report(path: Path) -> b234.B234HeatLayerAdjointScoutReport:
    return b234.B234HeatLayerAdjointScoutReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )


def test_builds_heat_layer_adjoint_reconnaissance(
    canonical_report: b234.B234HeatLayerAdjointScoutReport,
) -> None:
    assert canonical_report.verdict == "RECONNAISSANCE_ONLY"


def test_heat_coefficients_mean_and_winding_are_reconstructed() -> None:
    configuration = b234.canonical_configuration()
    phase = b234.phase_diagnostics(configuration)

    assert b234.point_response_coefficient(1) == pytest.approx(2.0 / 25.0)
    assert b234.point_response_coefficient(2) == pytest.approx(1.0 / 22.0)
    assert b234.heat_normalization_mass(0.01) == pytest.approx(
        exp(-0.04) / 22.0 - exp(-0.01) / 25.0,
        rel=0.0,
        abs=1e-18,
    )
    assert phase.mean_fprime_q < 0.0
    assert phase.winding_mean == -1.0
    assert phase.winding_error_from_minus_one == 0.0


def test_heat_phase_roots_and_resonance_signs_match_independent_reconnaissance() -> None:
    phase = b234.phase_diagnostics(b234.canonical_configuration())

    assert phase.plus_phase_root == pytest.approx(0.2176118123635467, abs=2e-15)
    assert phase.minus_phase_root == pytest.approx(0.3253816275790896, abs=2e-15)
    assert phase.plus_r4_at_b_equals_one == pytest.approx(
        0.0016346355606895234,
        rel=2e-13,
    )
    assert phase.minus_r4_at_b_equals_one == pytest.approx(
        0.00019714623598335,
        rel=2e-13,
    )
    assert phase.both_r4_positive_in_binary64


def test_initial_report_is_deterministic_and_numerically_self_consistent(
    canonical_report: b234.B234HeatLayerAdjointScoutReport,
) -> None:
    persisted = _load_report(INITIAL_REPORT)

    assert canonical_report == persisted
    assert persisted.payload.configuration.run_label == "initial_ladder"
    assert tuple(row.vertical_grid for row in persisted.payload.grids) == (2048, 4096)
    for grid in persisted.payload.grids:
        assert grid.q_odd_symmetry_defect < 3e-15
        assert grid.phase_reflection_defect < 5e-13
        assert grid.coefficient_reality_defect < 3e-15
        for cutoff in grid.cutoffs:
            assert cutoff.transport_skew_adjoint_defect < 3e-15
            assert cutoff.schur_solve_relative_residual < 1e-11
            assert 0.0 <= cutoff.aggregate_response_boundary_energy_fraction <= 1.0
            assert 0.0 <= cutoff.near_null_response_boundary_energy_fraction <= 1.0


def test_matrix_entries_have_the_exact_b233_sign_and_indexing() -> None:
    configuration = b234.canonical_configuration()
    profile = b234._profile_samples(configuration, 128)
    cutoff = b234.CutoffSpec(maximum_y_frequency=3, maximum_z_frequency=6)
    assembly = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    mode_index = {mode: index for index, mode in enumerate(assembly.modes)}
    input_mode = (1, 2)

    for y_shift, z_shift in ((2, -3), (-2, 3)):
        output_mode = (input_mode[0] + y_shift, input_mode[1] + z_shift)
        coefficient = profile.coefficients[abs(y_shift)][z_shift % 128]
        expected = -1j * (input_mode[1] - input_mode[0] * z_shift / y_shift) * coefficient
        observed = assembly.matrix[mode_index[output_mode], mode_index[input_mode]]

        assert observed == pytest.approx(expected, rel=0.0, abs=1e-18)


def test_mode_census_and_low_mode_order_are_exact() -> None:
    cutoff = b234.CutoffSpec(maximum_y_frequency=3, maximum_z_frequency=6)
    modes = b234._mode_census(cutoff)
    mode_index = {mode: index for index, mode in enumerate(modes)}
    selected_low_modes = tuple(modes[mode_index[mode]] for mode in b233.LOW_MODES)

    assert len(modes) == (2 * 3 + 1) * (2 * 6 + 1) - 1
    assert (0, 0) not in modes
    assert selected_low_modes == b233.LOW_MODES


def test_feshbach_uses_the_independent_negative_schur_sign() -> None:
    configuration = b234.canonical_configuration()
    profile = b234._profile_samples(configuration, 128)
    cutoff = b234.CutoffSpec(maximum_y_frequency=1, maximum_z_frequency=2)
    assembly = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    mode_index = {mode: index for index, mode in enumerate(assembly.modes)}
    low_indices = [mode_index[mode] for mode in b233.LOW_MODES]
    low_index_set = set(low_indices)
    high_indices = [index for index in range(len(assembly.modes)) if index not in low_index_set]
    low_low = assembly.matrix[np.ix_(low_indices, low_indices)]
    low_high = assembly.matrix[np.ix_(low_indices, high_indices)]
    high_low = assembly.matrix[np.ix_(high_indices, low_indices)]
    high_high = assembly.matrix[np.ix_(high_indices, high_indices)]
    expected = low_low - low_high @ np.linalg.solve(high_high, high_low)
    observed = b234._cutoff_computation(
        configuration,
        profile,
        cutoff,
        None,
        None,
    ).feshbach

    assert observed == pytest.approx(expected, rel=2e-15, abs=1e-18)


def test_grid_refinement_is_stable_but_cutoff_refinement_is_not() -> None:
    report = _load_report(INITIAL_REPORT)
    finest_grid = report.payload.grids[-1]

    assert all(
        row.change_from_previous_grid.comparison_available
        and row.change_from_previous_grid.relative_change < 2e-12
        for row in finest_grid.cutoffs
    )
    assert finest_grid.cutoffs[1].change_from_previous_cutoff.comparison_available
    assert finest_grid.cutoffs[1].change_from_previous_cutoff.relative_change > 0.9
    assert finest_grid.cutoffs[2].change_from_previous_cutoff.comparison_available
    assert finest_grid.cutoffs[2].change_from_previous_cutoff.relative_change > 10.0


def test_deep_ladder_records_a_late_near_null_hint_not_a_kernel_theorem() -> None:
    extended = _load_report(EXTENDED_REPORT)
    deep = _load_report(DEEP_REPORT)
    extended_rows = extended.payload.grids[0].cutoffs
    deep_rows = deep.payload.grids[0].cutoffs

    assert extended.payload.configuration.run_label == "extended_ladder"
    assert deep.payload.configuration.run_label == "deep_ladder"
    assert tuple(row.maximum_y_frequency for row in extended_rows) == (5, 6, 7)
    assert tuple(row.maximum_y_frequency for row in deep_rows) == (7, 8, 9)
    assert extended_rows[0].smallest_feshbach_singular_value > (
        extended_rows[2].smallest_feshbach_singular_value
    )
    assert extended_rows[2].smallest_feshbach_singular_value > (
        deep_rows[2].smallest_feshbach_singular_value
    )
    assert deep_rows[2].aggregate_response_boundary_energy_fraction < 0.01
    assert deep_rows[2].near_null_response_boundary_energy_fraction < 0.01
    assert not deep.payload.truth.current_adjoint_kernel_decided
    assert not deep.payload.truth.full_feshbach_residual_certified


def test_extended_report_is_fully_replayed(
    extended_report: b234.B234HeatLayerAdjointScoutReport,
) -> None:
    assert extended_report == _load_report(EXTENDED_REPORT)


def test_deep_report_is_fully_replayed(
    deep_report: b234.B234HeatLayerAdjointScoutReport,
) -> None:
    assert deep_report == _load_report(DEEP_REPORT)


def test_truth_boundary_excludes_the_compact_b218_and_every_proof_promotion() -> None:
    truth = _load_report(DEEP_REPORT).payload.truth

    assert truth.explicit_periodic_heat_kernel_profile_used
    assert not truth.exact_b218_compact_layer_used
    assert not truth.b227_compact_layer_theorem_applied
    assert truth.binary64_used
    assert not truth.outward_interval_arithmetic_used
    assert not truth.infinite_fourier_tail_bound_certified
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved


def test_report_digest_rejects_tampering() -> None:
    report = _load_report(INITIAL_REPORT)
    tampered = report.model_dump_json().replace(report.payload_sha256, "0" * 64)

    with pytest.raises(ValidationError, match="digest does not reconstruct"):
        b234.B234HeatLayerAdjointScoutReport.model_validate_json(tampered)
