from __future__ import annotations

import ast
import os
import subprocess
import sys
from collections.abc import Generator, Sequence
from hashlib import sha256
from math import fsum, pi
from pathlib import Path
from typing import Literal

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import g2_optimizer_reconnaissance as reconnaissance
from ns_persistence.experiments import g2_trajectory_depletion_diagnostics as diagnostics
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    DiagnosticValue,
    FourierVelocityField,
    G2OptimizerFourierField,
    freeze_optimizer_fourier_field,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_RECONNAISSANCE_SHA256 = "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
SOURCE_FIXED_FIELD_SHA256 = "a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db"
EXPECTED_RAW_FIELD_SHA256 = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d",
    "760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99",
)
EXPECTED_INTEGRATED_INITIAL_SHA256 = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d",
    "f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa",
)
EXPECTED_RESULT_SHA256 = "2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69"

type CheckpointFixture = tuple[
    reconnaissance._G2FixedFieldReevaluationExecution,
    diagnostics.G2TrajectoryDepletionResult,
]


def _freeze_in_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(reconnaissance, "NUMPY_IMPORTED_BEFORE_PACKAGE", False)
    monkeypatch.setattr(
        reconnaissance,
        "NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY",
        ("1", "1", "1", "1"),
    )
    for name in reconnaissance.NUMERICAL_THREAD_ENVIRONMENT:
        monkeypatch.setenv(name, "1")


@pytest.fixture(scope="module")
def checkpoint() -> Generator[CheckpointFixture]:
    with pytest.MonkeyPatch.context() as monkeypatch:
        _freeze_in_process_environment(monkeypatch)
        fixed_execution = reconnaissance._run_g2_fixed_field_reevaluation_execution()
        monkeypatch.setattr(
            reconnaissance,
            "_run_g2_fixed_field_reevaluation_execution",
            lambda: fixed_execution,
        )
        yield fixed_execution, diagnostics.run_g2_trajectory_depletion_diagnostics()


def _simpson(values: Sequence[DiagnosticValue], time_step: DiagnosticValue) -> DiagnosticValue:
    return (time_step / 3.0) * (
        values[0]
        + values[-1]
        + 4.0 * fsum(values[index] for index in range(1, len(values) - 1, 2))
        + 2.0 * fsum(values[index] for index in range(2, len(values) - 1, 2))
    )


def _signed_zero_drift(field: G2OptimizerFourierField) -> G2OptimizerFourierField:
    changed: FourierVelocityField = field.as_array().copy()
    changed[0, 0, 0, 0] = complex(-0.0, 0.0)
    drifted = freeze_optimizer_fourier_field(changed)
    assert drifted.to_bytes() != field.to_bytes()
    return drifted


def test_source_results_and_internal_wrapper_preserve_both_public_json_hashes(
    checkpoint: CheckpointFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_execution, _result = checkpoint
    source_payload = fixed_execution.source_reconnaissance_execution.result.model_dump_json()
    fixed_payload = fixed_execution.result.model_dump_json()
    assert sha256(source_payload.encode()).hexdigest() == SOURCE_RECONNAISSANCE_SHA256
    assert sha256(fixed_payload.encode()).hexdigest() == SOURCE_FIXED_FIELD_SHA256

    monkeypatch.setattr(
        reconnaissance,
        "_run_g2_fixed_field_reevaluation_execution",
        lambda: fixed_execution,
    )
    assert reconnaissance.run_g2_fixed_field_reevaluation() is fixed_execution.result


def test_checkpoint_scope_configuration_truth_boundary_and_preflight(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    assert result.scope.model_dump() == {
        "mode": "nonproduction",
        "evidence_tier": "E1",
        "persistence": "in_memory_only",
        "clay_door": "none",
        "scientific_ceiling": "finite_dimensional_diagnostic_evidence_only",
    }
    assert result.truth_boundary.fields_are_cascade_generations is False
    assert result.truth_boundary.eta_tau_sigma == "undefined"
    assert result.truth_boundary.causal_depletion_proof is False
    assert result.truth_boundary.continuum_conclusion is False
    assert result.truth_boundary.clay_conclusion is False
    assert result.truth_boundary.diagnostic_terms_have_independent_refinement is False
    assert result.truth_boundary.mechanism_promotion is False
    assert result.config == reconnaissance.frozen_g2_temporal_reevaluation_config()
    assert (result.config.grid_size, result.config.time_step, result.config.step_count) == (
        48,
        0.00025,
        60,
    )
    assert result.maximum_complete_ball_mode == 15
    assert result.lu_doering_convention == (
        "domain=[0,1)^3;E=one_half_vorticity_l2_squared;constant=27/(8*pi^4*nu^3)"
    )
    assert tuple(item.raw_transferred_field_sha256 for item in result.raw_field_preflights) == (
        EXPECTED_RAW_FIELD_SHA256
    )
    assert tuple(item.integrated_initial_state_sha256 for item in result.raw_field_preflights) == (
        EXPECTED_INTEGRATED_INITIAL_SHA256
    )
    assert all(item.passed for item in result.raw_field_preflights)
    assert all(item.shape == (3, 48, 48, 48) for item in result.raw_field_preflights)
    assert all(item.dtype == "<c16" for item in result.raw_field_preflights)
    assert all(item.layout == "C" for item in result.raw_field_preflights)
    assert all(item.enstrophy_relative_error <= 1.0e-14 for item in result.raw_field_preflights)


def test_checkpoint_has_two_complete_ordered_trajectories_and_frozen_tail_boundary(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    assert tuple(trajectory.role for trajectory in result.trajectories) == (
        "initial_optimizer_field",
        "accepted_iteration_5_field",
    )
    for trajectory in result.trajectories:
        assert len(trajectory.samples) == 61
        assert tuple(sample.step_index for sample in trajectory.samples) == tuple(range(61))
        assert tuple(sample.physical_time for sample in trajectory.samples) == tuple(
            index * result.config.time_step for index in range(61)
        )
        assert trajectory.tail_gate_status == "record_only_unfrozen"
        assert trajectory.evidence_level == "E1"
        assert len(trajectory.balance.prefixes) == 30
        assert tuple(prefix.step_index for prefix in trajectory.balance.prefixes) == tuple(
            range(2, 61, 2)
        )


def test_every_sample_reconstructs_pointwise_identities_and_depletion_factors(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    config = result.config
    for trajectory in result.trajectories:
        for sample in trajectory.samples:
            assert sample.kinetic_energy_derivative_direct == (
                -2.0 * config.viscosity * sample.enstrophy
            )
            assert sample.enstrophy_derivative_direct == (
                sample.spectrally_exact_vortex_stretching - config.viscosity * sample.palinstrophy
            )
            kinetic_denominator = max(
                abs(sample.kinetic_energy_derivative_fourier),
                abs(sample.kinetic_energy_derivative_direct),
                1.0e-14 * sample.kinetic_energy / config.final_time,
            )
            assert sample.kinetic_derivative_relative_error == abs(
                sample.kinetic_energy_derivative_fourier - sample.kinetic_energy_derivative_direct
            ) / max(kinetic_denominator, diagnostics.RELATIVE_DENOMINATOR_FLOOR)
            enstrophy_denominator = max(
                abs(sample.enstrophy_derivative_fourier),
                abs(sample.spectrally_exact_vortex_stretching),
                config.viscosity * sample.palinstrophy,
                1.0e-14 * sample.enstrophy / config.final_time,
            )
            assert sample.enstrophy_derivative_relative_error == abs(
                sample.enstrophy_derivative_fourier - sample.enstrophy_derivative_direct
            ) / max(enstrophy_denominator, diagnostics.RELATIVE_DENOMINATOR_FLOOR)
            strain_denominator = (
                2.0 * sample.enstrophy * sample.grid_resolved_strain_frobenius_maximum
            )
            assert sample.grid_resolved_chi_magnitude == (
                sample.grid_resolved_absolute_stretching / strain_denominator
            )
            assert sample.grid_resolved_chi_cancellation == (
                sample.spectrally_exact_vortex_stretching / sample.grid_resolved_absolute_stretching
            )
            assert sample.grid_resolved_chi_stretch == (
                sample.spectrally_exact_vortex_stretching / strain_denominator
            )
            assert sample.grid_resolved_chi_stretch == pytest.approx(
                sample.grid_resolved_chi_magnitude * sample.grid_resolved_chi_cancellation,
                rel=1.0e-15,
                abs=1.0e-18,
            )
            viscous_dissipation = config.viscosity * sample.palinstrophy
            assert sample.stretching_to_viscous_dissipation_ratio == (
                sample.spectrally_exact_vortex_stretching / viscous_dissipation
            )
            assert (sample.enstrophy_derivative_direct > 0.0) is (
                sample.stretching_to_viscous_dissipation_ratio > 1.0
            )
            lu_denominator = 27.0 / (8.0 * pi**4 * config.viscosity**3) * sample.enstrophy**3
            assert sample.lu_doering_ratio == sample.enstrophy_derivative_fourier / lu_denominator
            assert 0.0 <= sample.tail_enstrophy_fraction <= 1.0
            assert 0.0 <= sample.exterior_complete_ball_enstrophy_fraction <= 1.0
            assert (
                sample.exterior_complete_ball_enstrophy_fraction <= sample.tail_enstrophy_fraction
            )
            assert sample.zero_mean_maximum == 0.0
            assert sample.outside_dealias_mask_maximum == 0.0
            assert sample.passed


def test_initial_samples_reconstruct_fourier_invariants_tail_and_peak_mode(
    checkpoint: CheckpointFixture,
) -> None:
    fixed_execution, result = checkpoint
    operators = SpectralOperators(result.config)
    mode_squared = np.sum(operators.mode_numbers**2, axis=0)
    tail_mask = 25.0 * mode_squared >= 16.0 * result.maximum_complete_ball_mode**2
    exterior_mask = mode_squared > result.maximum_complete_ball_mode**2
    for transfer, trajectory in zip(
        fixed_execution.transfers,
        result.trajectories,
        strict=True,
    ):
        field = operators.project(operators.project(transfer.transferred_field.as_array()))
        sample = trajectory.samples[0]
        vorticity = operators.curl_hat(field)
        spectral_density = np.sum(np.abs(vorticity) ** 2, axis=0)
        modal_density = np.asarray(
            0.5 * operators.volume * spectral_density,
            dtype=np.float64,
        )
        density_total = float(np.sum(modal_density))
        assert sample.kinetic_energy == 0.5 * operators.energy_inner_product(field, field)
        assert sample.enstrophy == 0.5 * operators.energy_inner_product(vorticity, vorticity)
        assert sample.helicity == operators.energy_inner_product(field, vorticity)
        assert sample.palinstrophy == float(
            operators.volume * np.sum(operators.wave_number_squared * spectral_density)
        )
        assert sample.tail_enstrophy_fraction == float(
            np.sum(modal_density[tail_mask]) / density_total
        )
        assert sample.exterior_complete_ball_enstrophy_fraction == float(
            np.sum(modal_density[exterior_mask]) / density_total
        )
        peak_mode, peak_density = diagnostics._peak_mode(operators, modal_density)
        assert sample.peak_mode == peak_mode
        assert sample.peak_mode_enstrophy_density == peak_density


def test_peak_mode_tie_break_prefers_radius_then_lexicographic_order() -> None:
    operators = SpectralOperators(reconnaissance.frozen_g2_temporal_reevaluation_config())
    density = np.zeros((48, 48, 48), dtype=np.float64)
    density[1, 0, 0] = 2.0
    density[0, 2, 0] = 2.0
    density[0, 0, 2] = 2.0
    mode, value = diagnostics._peak_mode(operators, density)
    assert mode == (0, 0, 2)
    assert value == 2.0


def test_every_even_simpson_prefix_reconstructs_both_balances(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    config = result.config
    for trajectory in result.trajectories:
        samples = trajectory.samples
        for prefix in trajectory.balance.prefixes:
            prefix_samples = samples[: prefix.step_index + 1]
            integrated_enstrophy = _simpson(
                tuple(sample.enstrophy for sample in prefix_samples),
                config.time_step,
            )
            integrated_stretching = _simpson(
                tuple(sample.spectrally_exact_vortex_stretching for sample in prefix_samples),
                config.time_step,
            )
            integrated_palinstrophy = _simpson(
                tuple(sample.palinstrophy for sample in prefix_samples),
                config.time_step,
            )
            assert prefix.integrated_enstrophy == integrated_enstrophy
            assert prefix.integrated_spectrally_exact_vortex_stretching == integrated_stretching
            assert prefix.integrated_palinstrophy == integrated_palinstrophy
            assert prefix.integrated_kinetic_dissipation == (
                2.0 * config.viscosity * integrated_enstrophy
            )
            assert prefix.kinetic_energy_change == (
                prefix_samples[-1].kinetic_energy - prefix_samples[0].kinetic_energy
            )
            assert prefix.enstrophy_change == (
                prefix_samples[-1].enstrophy - prefix_samples[0].enstrophy
            )
            assert prefix.passed
        assert trajectory.balance.maximum_kinetic_energy_relative_residual == max(
            prefix.kinetic_energy_relative_residual for prefix in trajectory.balance.prefixes
        )
        assert trajectory.balance.maximum_enstrophy_relative_residual == max(
            prefix.enstrophy_relative_residual for prefix in trajectory.balance.prefixes
        )
        assert trajectory.balance.passed


def test_decomposition_reconstructs_from_separately_integrated_trajectories(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    initial, fifth = result.trajectories
    decomposition = result.decomposition
    assert decomposition.terminal_enstrophy_difference == (
        fifth.samples[-1].enstrophy - initial.samples[-1].enstrophy
    )
    assert decomposition.terminal_enstrophy_difference == diagnostics.SOURCE_TEMPORAL_GAIN
    assert decomposition.initial_enstrophy_difference == (
        fifth.samples[0].enstrophy - initial.samples[0].enstrophy
    )
    assert decomposition.integrated_stretching_difference == (
        fifth.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
        - initial.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
    )
    assert decomposition.integrated_viscous_difference == -result.config.viscosity * (
        fifth.balance.prefixes[-1].integrated_palinstrophy
        - initial.balance.prefixes[-1].integrated_palinstrophy
    )
    assert decomposition.residual == decomposition.terminal_enstrophy_difference - (
        decomposition.initial_enstrophy_difference
        + decomposition.integrated_stretching_difference
        + decomposition.integrated_viscous_difference
    )
    assert decomposition.relative_residual > diagnostics.DECOMPOSITION_TOLERANCE
    assert decomposition.relative_residual <= diagnostics.BALANCE_TOLERANCE
    assert decomposition.arithmetic_reconstruction_relative_error == 0.0
    assert decomposition.paired_balance_passed
    assert decomposition.arithmetic_reconstruction_passed
    assert decomposition.passed
    assert result.gate_decision.pointwise_passed
    assert result.gate_decision.integrated_balances_passed
    assert result.gate_decision.decomposition_passed
    assert result.status == "passed"
    assert result.passed


def test_coherent_failed_gate_decision_serializes_but_forged_pass_is_rejected() -> None:
    coherent = diagnostics.G2TrajectoryGateDecision(
        preflight_passed=True,
        pointwise_passed=True,
        integrated_balances_passed=True,
        decomposition_passed=False,
        passed=False,
    )
    assert (
        diagnostics.G2TrajectoryGateDecision.model_validate_json(
            coherent.model_dump_json(),
            strict=True,
        )
        == coherent
    )
    forged = coherent.model_dump()
    forged["passed"] = True
    with pytest.raises(ValidationError, match="does not reconstruct"):
        diagnostics.G2TrajectoryGateDecision.model_validate(forged, strict=True)


def test_coherent_full_failed_result_replays(checkpoint: CheckpointFixture) -> None:
    _fixed_execution, result = checkpoint
    payload = result.model_dump()
    first_sample = payload["trajectories"][0]["samples"][0]
    first_sample["maximum_stage_cfl"] = 0.4000000000000001
    first_sample["cfl_passed"] = False
    first_sample["passed"] = False
    payload["trajectories"][0]["passed"] = False
    payload["gate_decision"]["pointwise_passed"] = False
    payload["gate_decision"]["passed"] = False
    payload["status"] = "failed"
    payload["passed"] = False
    replayed = diagnostics.G2TrajectoryDepletionResult.model_validate(payload, strict=True)
    assert replayed.status == "failed"
    assert not replayed.passed
    assert not replayed.trajectories[0].samples[0].cfl_passed


@pytest.mark.parametrize("field_name", ("status", "passed"))
def test_complete_result_rejects_forged_gate_status(
    field_name: Literal["status", "passed"],
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    payload = result.model_dump()
    payload[field_name] = "failed" if field_name == "status" else False
    with pytest.raises(ValidationError, match="does not reconstruct"):
        diagnostics.G2TrajectoryDepletionResult.model_validate(payload, strict=True)


def test_result_rejects_cotampered_projected_initial_state_identity(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    payload = result.model_dump()
    forged_sha256 = "0" * 64
    payload["raw_field_preflights"][0]["integrated_initial_state_sha256"] = forged_sha256
    payload["trajectories"][0]["integrated_initial_state_sha256"] = forged_sha256
    with pytest.raises(ValidationError, match="does not reconstruct"):
        diagnostics.G2TrajectoryDepletionResult.model_validate(payload, strict=True)


def test_sample_rejects_cotampered_chi_and_pass_flag(checkpoint: CheckpointFixture) -> None:
    _fixed_execution, result = checkpoint
    payload = result.trajectories[0].samples[0].model_dump()
    chi_stretch = payload["grid_resolved_chi_stretch"]
    assert isinstance(chi_stretch, float)
    payload["grid_resolved_chi_stretch"] = chi_stretch + 1.0e-6
    with pytest.raises(ValidationError, match="do not reconstruct"):
        diagnostics.G2TrajectoryDiagnosticSample.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field_name", "forged_value"),
    (
        ("exterior_complete_ball_enstrophy_fraction", 1.0),
        ("peak_mode", (16, 0, 0)),
        ("peak_mode", (0, 0, 0)),
        ("peak_mode_enstrophy_density", 100.0),
        ("peak_mode", (15, 0, 0)),
    ),
)
def test_sample_rejects_inconsistent_spectral_summary(
    field_name: Literal[
        "exterior_complete_ball_enstrophy_fraction",
        "peak_mode",
        "peak_mode_enstrophy_density",
    ],
    forged_value: float | tuple[int, int, int],
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    payload = result.trajectories[0].samples[0].model_dump()
    payload[field_name] = forged_value
    with pytest.raises(ValidationError, match="do not reconstruct"):
        diagnostics.G2TrajectoryDiagnosticSample.model_validate(payload, strict=True)


def test_sample_rejects_cotampered_lu_doering_ratio_and_pass_flag(
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    payload = result.trajectories[0].samples[0].model_dump()
    payload["lu_doering_ratio"] = 0.0
    payload["lu_doering_passed"] = True
    with pytest.raises(ValidationError, match="do not reconstruct"):
        diagnostics.G2TrajectoryDiagnosticSample.model_validate(payload, strict=True)


@pytest.mark.parametrize("identity", ("kinetic", "enstrophy"))
def test_sample_rejects_cotampered_direct_derivative_and_relative_error(
    identity: Literal["kinetic", "enstrophy"],
    checkpoint: CheckpointFixture,
) -> None:
    _fixed_execution, result = checkpoint
    sample = result.trajectories[0].samples[0]
    payload = sample.model_dump()
    if identity == "kinetic":
        drifted_direct = sample.kinetic_energy_derivative_direct * (1.0 + 1.0e-12)
        denominator = max(
            abs(sample.kinetic_energy_derivative_fourier),
            abs(drifted_direct),
            1.0e-14 * sample.kinetic_energy / result.config.final_time,
        )
        payload["kinetic_energy_derivative_direct"] = drifted_direct
        payload["kinetic_derivative_relative_error"] = abs(
            sample.kinetic_energy_derivative_fourier - drifted_direct
        ) / max(denominator, diagnostics.RELATIVE_DENOMINATOR_FLOOR)
    else:
        drifted_direct = sample.enstrophy_derivative_direct * (1.0 + 1.0e-12)
        denominator = max(
            abs(sample.enstrophy_derivative_fourier),
            abs(sample.spectrally_exact_vortex_stretching),
            result.config.viscosity * sample.palinstrophy,
            1.0e-14 * sample.enstrophy / result.config.final_time,
        )
        payload["enstrophy_derivative_direct"] = drifted_direct
        payload["enstrophy_derivative_relative_error"] = abs(
            sample.enstrophy_derivative_fourier - drifted_direct
        ) / max(denominator, diagnostics.RELATIVE_DENOMINATOR_FLOOR)
    with pytest.raises(ValidationError, match="do not reconstruct"):
        diagnostics.G2TrajectoryDiagnosticSample.model_validate(payload, strict=True)


def test_zero_absolute_stretching_has_a_valid_degenerate_chi_reconstruction(
    checkpoint: CheckpointFixture,
) -> None:
    assert diagnostics._chi_values_pass(0.0, None, 0.0, None, 0.0)
    assert not diagnostics._chi_values_pass(0.0, None, 1.0e-12, None, 1.0e-12)

    _fixed_execution, result = checkpoint
    sample = result.trajectories[0].samples[0]
    payload = sample.model_dump()
    enstrophy_direct = -result.config.viscosity * sample.palinstrophy
    enstrophy_denominator = max(
        abs(sample.enstrophy_derivative_fourier),
        result.config.viscosity * sample.palinstrophy,
        1.0e-14 * sample.enstrophy / result.config.final_time,
    )
    enstrophy_error = abs(sample.enstrophy_derivative_fourier - enstrophy_direct) / max(
        enstrophy_denominator, diagnostics.RELATIVE_DENOMINATOR_FLOOR
    )
    pointwise_passed = (
        sample.kinetic_derivative_relative_error <= diagnostics.POINTWISE_IDENTITY_TOLERANCE
        and enstrophy_error <= diagnostics.POINTWISE_IDENTITY_TOLERANCE
    )
    payload["spectrally_exact_vortex_stretching"] = 0.0
    payload["enstrophy_derivative_direct"] = enstrophy_direct
    payload["enstrophy_derivative_relative_error"] = enstrophy_error
    payload["grid_resolved_absolute_stretching"] = 0.0
    payload["grid_resolved_chi_magnitude"] = 0.0
    payload["grid_resolved_chi_cancellation"] = None
    payload["grid_resolved_chi_stretch"] = 0.0
    payload["chi_product_relative_error"] = None
    payload["stretching_to_viscous_dissipation_ratio"] = 0.0
    payload["pointwise_identities_passed"] = pointwise_passed
    payload["chi_passed"] = True
    payload["passed"] = pointwise_passed
    reconstructed = diagnostics.G2TrajectoryDiagnosticSample.model_validate(payload, strict=True)
    assert reconstructed.grid_resolved_chi_magnitude == 0.0
    assert reconstructed.grid_resolved_chi_cancellation is None
    assert reconstructed.grid_resolved_chi_stretch == 0.0
    assert reconstructed.chi_passed


@pytest.mark.parametrize("mutation", ("source", "fixed_result", "fifth_transfer"))
def test_identity_mutations_abort_before_every_diagnostic_integration(
    mutation: Literal["source", "fixed_result", "fifth_transfer"],
    checkpoint: CheckpointFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_execution, _result = checkpoint
    drifted = fixed_execution
    if mutation == "source":
        source_execution = fixed_execution.source_reconnaissance_execution
        source_result = source_execution.result.model_copy(
            update={"initial_enstrophy_relative_error": 1.0e-9}
        )
        drifted = fixed_execution.model_copy(
            update={
                "source_reconnaissance_execution": source_execution.model_copy(
                    update={"result": source_result}
                )
            }
        )
    elif mutation == "fixed_result":
        drifted = fixed_execution.model_copy(
            update={
                "result": fixed_execution.result.model_copy(
                    update={"combined_refinement_uncertainty": 1.0}
                )
            }
        )
    else:
        transfers = list(fixed_execution.transfers)
        transfers[1] = transfers[1].model_copy(
            update={"transferred_field": _signed_zero_drift(transfers[1].transferred_field)}
        )
        drifted = fixed_execution.model_copy(update={"transfers": tuple(transfers)})

    integration_calls = 0

    def forbidden_integration(*_arguments: object) -> object:
        nonlocal integration_calls
        integration_calls += 1
        raise AssertionError("diagnostic integration started before every identity preflight")

    monkeypatch.setattr(
        reconnaissance,
        "_run_g2_fixed_field_reevaluation_execution",
        lambda: drifted,
    )
    monkeypatch.setattr(diagnostics, "_integrate_trajectory", forbidden_integration)
    with pytest.raises((RuntimeError, ValidationError), match=r"G2|fixed-field"):
        diagnostics.run_g2_trajectory_depletion_diagnostics()
    assert integration_calls == 0


def test_both_raw_field_preflights_finish_before_first_diagnostic_integration(
    checkpoint: CheckpointFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_execution, _result = checkpoint
    original_preflight = diagnostics._raw_transferred_field_preflight
    preflight_roles: list[diagnostics.G2TrajectoryRole] = []
    integration_calls = 0

    def fail_on_fifth_preflight(
        role: diagnostics.G2TrajectoryRole,
        field: G2OptimizerFourierField,
    ) -> tuple[diagnostics.G2RawTransferredFieldPreflight, G2OptimizerFourierField]:
        preflight_roles.append(role)
        if role == "accepted_iteration_5_field":
            raise RuntimeError("injected fifth raw-field preflight failure")
        return original_preflight(role, field)

    def forbidden_integration(*_arguments: object) -> object:
        nonlocal integration_calls
        integration_calls += 1
        raise AssertionError("diagnostic integration preceded the fifth raw-field preflight")

    monkeypatch.setattr(
        reconnaissance,
        "_run_g2_fixed_field_reevaluation_execution",
        lambda: fixed_execution,
    )
    monkeypatch.setattr(diagnostics, "_raw_transferred_field_preflight", fail_on_fifth_preflight)
    monkeypatch.setattr(diagnostics, "_integrate_trajectory", forbidden_integration)
    with pytest.raises(RuntimeError, match="fifth raw-field"):
        diagnostics.run_g2_trajectory_depletion_diagnostics()
    assert preflight_roles == ["initial_optimizer_field", "accepted_iteration_5_field"]
    assert integration_calls == 0


def test_complete_result_is_byte_deterministic_in_process(
    checkpoint: CheckpointFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fixed_execution, result = checkpoint
    monkeypatch.setattr(
        reconnaissance,
        "_run_g2_fixed_field_reevaluation_execution",
        lambda: fixed_execution,
    )
    replay = diagnostics.run_g2_trajectory_depletion_diagnostics()
    assert replay.model_dump_json() == result.model_dump_json()
    assert sha256(result.model_dump_json().encode()).hexdigest() == EXPECTED_RESULT_SHA256


def test_complete_result_fresh_process_matches_json_and_sha256(
    checkpoint: CheckpointFixture,
    tmp_path: Path,
) -> None:
    _fixed_execution, result = checkpoint
    environment = os.environ.copy()
    for name in reconnaissance.NUMERICAL_THREAD_ENVIRONMENT:
        environment[name] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONPYCACHEPREFIX"] = str(tmp_path / "trajectory-pycache")
    script = "\n".join(
        (
            "import sys",
            "from hashlib import sha256",
            "from ns_persistence.experiments.g2_trajectory_depletion_diagnostics "
            "import run_g2_trajectory_depletion_diagnostics",
            "payload = run_g2_trajectory_depletion_diagnostics().model_dump_json()",
            "sys.stdout.write(payload + '\\n' + sha256(payload.encode()).hexdigest())",
        )
    )
    completed = subprocess.run(
        (sys.executable, "-c", script),
        cwd=PROJECT_ROOT,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    payload, payload_sha256 = completed.stdout.splitlines()
    assert payload == result.model_dump_json()
    assert payload_sha256 == sha256(payload.encode()).hexdigest()
    assert payload_sha256 == EXPECTED_RESULT_SHA256


def test_runner_ast_has_no_filesystem_writes_or_packet2c_path() -> None:
    source_path = (
        PROJECT_ROOT / "src/ns_persistence/experiments/g2_trajectory_depletion_diagnostics.py"
    )
    source = source_path.read_text()
    tree = ast.parse(source)
    forbidden_attributes = {"open", "save", "savez", "savetxt", "write_bytes", "write_text"}
    assert "packet2c" not in source.lower()
    assert not any(
        isinstance(node, ast.Call)
        and (
            (isinstance(node.func, ast.Name) and node.func.id == "open")
            or (isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_attributes)
        )
        for node in ast.walk(tree)
    )
